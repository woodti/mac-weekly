"""Run from the repository root with Python 3.9+."""
import argparse
import json
import os
import re
import shutil
import subprocess
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.request import Request, urlopen

tools = json.loads(Path('data/tools.yaml').read_text())
index = Path('INDEX.md')


def render():
    lines = ['# Mac 工具索引', '', '[返回周刊](README.md) · [反馈变化](https://github.com/woodti/mac-weekly/issues/new/choose)', '',
             '状态由编辑复核后更新。正常表示核查时仓库未归档且一年内有推送。许可列仅列 GitHub API 识别结果，双许可等细节请以源码为准。', '',
             '| 工具 | 专场 | 安装 | 价格 | 主语言 | 许可信号 | 状态 |',
             '| --- | --- | --- | --- | --- | --- | --- |']
    seen = set()
    for t in tools:
        repo, issue, kind = t['repo'], t['issue'], t['type']
        if repo.lower() in seen or not re.fullmatch(r'[\w.-]+/[\w.-]+', repo):
            raise ValueError(repo)
        seen.add(repo.lower())
        if kind not in ('CLI', 'GUI', 'TUI') or not re.fullmatch(r'\d{3,}', issue):
            raise ValueError(t)
        path = Path(f'issues/{issue}.md')
        if t['name'].lower() not in path.read_text().lower():
            raise ValueError(path)
        package = ('--cask ' if kind == 'GUI' else '') + t['brew']
        catalog = 'cask' if kind == 'GUI' else 'formula'
        lines.append(f"| [{t['name']}]({t['url']}) | [{kind} #{issue}]({path}) | "
                     f"[`brew install {package}`](https://formulae.brew.sh/{catalog}/{t['brew']}) | "
                     f"{t['price']} | {t['stack']} | [{t['github_license']}](https://github.com/{repo}) | {t['status']} |")
    return '\n'.join(lines) + '\n'


def signals(t, info):
    if info['archived']:
        yield '仓库已归档'
    elif info['pushed_at'] is None or datetime.fromisoformat(info['pushed_at'].replace('Z', '+00:00')) < datetime.now(timezone.utc) - timedelta(days=365):
        yield '一年内未发现推送'
    license_id = (info.get('license') or {}).get('spdx_id')
    if license_id != t['github_license']:
        yield f"许可信号变化 {t['github_license']} → {license_id or '未识别'}"


def audit():
    warnings = []
    headers = {'User-Agent': 'woodti-mac-weekly'}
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
            warnings.extend(f'- {repo} · {msg}' for msg in signals(t, info))
        except (OSError, ValueError, KeyError, subprocess.SubprocessError) as e:
            warnings.append(f'- {repo} · GitHub 查询失败 {e}')
        try:
            with urlopen(Request(t['url'], headers=headers), timeout=12) as r:
                r.read(1)
        except OSError as e:
            warnings.append(f"- {repo} · 主页待复查 {e}")
    print(f'核查 {len(tools)} 款，异常信号 {len(warnings)} 条。网络错误需复查，价格请人工核对。')
    print(*warnings, sep='\n')


def draft(number, kind):
    if not re.fullmatch(r'\d{3,}', number) or Path(f'issues/{number}.md').exists():
        raise ValueError('请指定未使用的三位以上期号')
    Path('drafts').mkdir(exist_ok=True)
    with Path(f'drafts/{number}.md').open('x') as f:
        f.write(f'# {number} · {kind} ｜ 待填标题\n\n[周刊首页](../README.md) · [查看工具现状](../INDEX.md)\n\n')
        for _ in range(1 if kind == 'TUI' else 4):
            f.write('## 工具名\n\n- 官方来源与安装命令\n- 使用场景\n- 实测环境、步骤与输出\n- 限制与替代\n\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest='cmd', required=True)
    for cmd in ('index', 'check', 'audit'):
        commands.add_parser(cmd)
    new = commands.add_parser('draft')
    new.add_argument('number')
    new.add_argument('kind', choices=['CLI', 'TUI', 'GUI'])
    args = parser.parse_args()
    if args.cmd == 'index':
        index.write_text(render())
    elif args.cmd == 'check':
        if index.read_text() != render():
            raise SystemExit('请运行 python3 scripts/weekly.py index')
        for path in [Path('README.md'), index, *Path('issues').glob('*.md')]:
            for link in re.findall(r'\]\(([^)]+)\)', path.read_text()):
                if not link.startswith('https://') and not (path.parent / link).exists():
                    raise SystemExit(f'{path} 缺少 {link}')
    elif args.cmd == 'audit':
        audit()
    else:
        draft(args.number, args.kind)
