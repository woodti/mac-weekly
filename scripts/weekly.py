"""mac-weekly 维护脚本。在仓库根目录用 Python 3.9+ 运行，无需额外依赖。

  index               由 data/tools.json 生成 INDEX.md
  check               校验数据、索引和站内链接
  audit               巡检归档、停更、许可变化和主页可达性，输出 Markdown 报告
  draft 004 CLI       按专场模板生成 drafts/004.md
  release 004         打印把某期发成 GitHub Release 的命令
"""
import argparse
import json
import os
import re
import shutil
import subprocess
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.request import Request, urlopen

REPO = 'woodti/mac-weekly'
TOOLS = Path('data/tools.json')
INDEX = Path('INDEX.md')
KINDS = ('CLI', 'TUI', 'GUI')
STATUS = {
    'active': '🟢 正常',
    'stale': '🟡 一年未更新',
    'archived': '🔴 已归档',
    'paid_changed': '💸 已转付费',
    'closed_source': '🔒 已闭源',
}


def load():
    tools = json.loads(TOOLS.read_text())
    seen = set()
    for t in tools:
        key = t['repo'].lower()
        if key in seen or not re.fullmatch(r'[\w.-]+/[\w.-]+', t['repo']):
            raise SystemExit(f"tools.json：repo 重复或格式错误 {t['repo']}")
        seen.add(key)
        if t['type'] not in KINDS or not re.fullmatch(r'\d{3,}', t['issue']) or t['status'] not in STATUS:
            raise SystemExit(f"tools.json：type、issue 或 status 不合法 {t['name']}")
        path = Path(f"issues/{t['issue']}.md")
        if not path.exists() or t['name'].lower() not in path.read_text().lower():
            raise SystemExit(f"{path} 里找不到 {t['name']}")
    return tools


def install(t):
    return f"brew install {'--cask ' if t['type'] == 'GUI' else ''}{t['brew']}"


def render(tools):
    lines = [
        '# 工具总索引', '',
        '[返回周刊](README.md) · [反馈状态变化](https://github.com/woodti/mac-weekly/issues/new/choose)', '',
        '推荐过的全部工具。正文保留发刊时的体验，价格和维护状态以这里为准。'
        '状态每月自动巡检、人工复核后更新；许可列取自 GitHub 识别结果，双许可等细节以源码为准。', '',
        '| 工具 | 专场 | 安装 | 收费 | 技术栈 | 许可 | 状态 |',
        '| --- | --- | --- | --- | --- | --- | --- |',
    ]
    for kind in KINDS:
        for t in tools:
            if t['type'] != kind:
                continue
            catalog = 'cask' if kind == 'GUI' else 'formula'
            lines.append(
                f"| [{t['name']}]({t['url']}) | [{kind} #{t['issue']}](issues/{t['issue']}.md) | "
                f"[`{install(t)}`](https://formulae.brew.sh/{catalog}/{t['brew']}) | "
                f"{t['pricing']} | {t['stack']} | {t['license']} | {STATUS[t['status']]} |")
    return '\n'.join(lines) + '\n'


def check(tools):
    if INDEX.read_text() != render(tools):
        raise SystemExit('INDEX.md 已过期，请运行 python3 scripts/weekly.py index')
    pages = [Path('README.md'), Path('FAQ.md'), INDEX, *Path('issues').glob('*.md')]
    for path in pages:
        for link in re.findall(r'\]\(([^)#]+)', path.read_text()):
            if not link.startswith('https://') and not (path.parent / link).exists():
                raise SystemExit(f'{path} 链接失效：{link}')
    readme = Path('README.md').read_text()
    for path in Path('issues').glob('*.md'):
        if f'issues/{path.name}' not in readme:
            raise SystemExit(f'README 往期目录缺少 {path}')
        if not path.read_text().startswith(f'# Issue #{path.stem} ['):
            raise SystemExit(f'{path} 标题应为 # Issue #{path.stem} [专场] 标题')


def signals(t, info):
    if info.get('archived'):
        yield '仓库已归档，建议改为 archived'
    elif not info.get('pushed_at') or datetime.fromisoformat(info['pushed_at'].replace('Z', '+00:00')) < datetime.now(timezone.utc) - timedelta(days=365):
        yield '一年内没有推送，建议改为 stale'
    spdx = (info.get('license') or {}).get('spdx_id')
    if spdx != t['license']:
        yield f"许可变化 {t['license']} → {spdx or '未识别'}"


def audit(tools):
    warnings = []
    headers = {'User-Agent': 'mac-weekly-audit'}
    token = os.getenv('GH_TOKEN')
    for t in tools:
        repo = t['repo']
        try:
            if not token and shutil.which('gh'):
                info = json.loads(subprocess.check_output(['gh', 'api', 'repos/' + repo], timeout=20))
            else:
                auth = {'Authorization': 'Bearer ' + token} if token else {}
                with urlopen(Request('https://api.github.com/repos/' + repo, headers={**headers, **auth}), timeout=12) as r:
                    info = json.load(r)
            warnings += [f"- **{t['name']}**（#{t['issue']}）{msg}" for msg in signals(t, info)]
        except (OSError, ValueError, KeyError, subprocess.SubprocessError) as e:
            warnings.append(f"- **{t['name']}** GitHub 查询失败：{e}")
        try:
            with urlopen(Request(t['url'], headers=headers), timeout=12) as r:
                r.read(1)
        except OSError as e:
            warnings.append(f"- **{t['name']}** 主页无法访问：{e}")
    print(f'巡检 {len(tools)} 款工具，发现 {len(warnings)} 条需要复核。')
    print('涨价和闭源要看官方公告，API 判断不了；确认后修改 data/tools.json 的 status 并重新生成索引。\n')
    print('\n'.join(warnings) or '全部正常。')
    return warnings


TEMPLATE_HEAD = '''# Issue #{number} [{kind}] 待填标题

> 实测快照：{date} · macOS 版本 · 工具版本。价格与维护状态以 [工具总索引](../INDEX.md) 为准。

{intro}

---
'''

TEMPLATE_TOOL = '''
## {n}. 工具名 —— 一句话说清它替代或解决了什么

`收费模式` `技术栈` `许可` · 实测版本 · [GitHub](链接)

```sh
{install}

# 两三条能直接复制运行的常用命令
```

一两句话：它解决什么具体问题，什么场景下会用到。

实测：怎么测的、测出了什么数字，用表格或一句话写清楚。

用之前要知道的事：默认设置里的坑、要哪些权限、有什么限制。

适合谁、不适合谁，不装的话用什么代替。没实测的写明“资料选编”。

---
'''

TEMPLATE_TUI = '''
`收费模式` `技术栈` `许可` · [GitHub](链接)

![演示动图](动图链接)

```sh
brew install 工具名
```

---

## 记住这几个键就够用

| 按键 | 作用 |
| --- | --- |
|  |  |

## 用它解决一个具体问题

按键顺序和每一步看到的画面。

## 它有多轻

## 用之前最好知道的几件事

## 值不值得装

---
'''

TEMPLATE_TAIL = '''
## 下期预告

> 觉得有用欢迎点个 Star，或 Watch → Custom → Releases 订阅更新。自己开发了 Mac 工具，或挖到了宝藏软件，欢迎[提交自荐](https://github.com/woodti/mac-weekly/issues/new/choose)。
'''

INTRO = {
    'CLI': '周一是 CLI 专场。本期 N 款……',
    'TUI': '周三是 TUI 专场，每期只精讲一款。本期是……',
    'GUI': '周五是 GUI 专场。本期 N 款……',
}


def draft(number, kind):
    if not re.fullmatch(r'\d{3,}', number) or Path(f'issues/{number}.md').exists():
        raise SystemExit('请指定一个还没用过的三位期号')
    Path('drafts').mkdir(exist_ok=True)
    text = TEMPLATE_HEAD.format(number=number, kind=kind, date=datetime.now().date(), intro=INTRO[kind])
    if kind == 'TUI':
        text += TEMPLATE_TUI
    else:
        cmd = 'brew install --cask 工具名' if kind == 'GUI' else 'brew install 工具名'
        text += ''.join(TEMPLATE_TOOL.format(n=n, install=cmd) for n in range(1, 5))
    with Path(f'drafts/{number}.md').open('x') as f:
        f.write(text + TEMPLATE_TAIL)
    print(f'已生成 drafts/{number}.md')


def release(number):
    path = Path(f'issues/{number}.md')
    title = path.read_text().splitlines()[0].lstrip('# ').strip()
    url = f'https://github.com/{REPO}/blob/main/issues/{number}.md'
    print(f'gh release create issue-{number} --title "{title}" --notes "阅读全文：{url}"')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest='cmd', required=True)
    for cmd in ('index', 'check', 'audit'):
        commands.add_parser(cmd)
    new = commands.add_parser('draft')
    new.add_argument('number')
    new.add_argument('kind', choices=KINDS)
    pub = commands.add_parser('release')
    pub.add_argument('number')
    args = parser.parse_args()
    if args.cmd == 'draft':
        draft(args.number, args.kind)
    elif args.cmd == 'release':
        release(args.number)
    else:
        tools = load()
        if args.cmd == 'index':
            INDEX.write_text(render(tools))
        elif args.cmd == 'check':
            check(tools)
            print('检查通过')
        else:
            audit(tools)
