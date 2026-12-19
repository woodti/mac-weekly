// 从仓库根目录读取周刊正文和工具数据。网站不另存内容，只负责排版。
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { resolve } from 'node:path';
import { Marked } from 'marked';

export const BASE = '/weekly';
export const ORIGIN = 'https://woodui.com';
export const REPO = 'https://github.com/woodti/mac-weekly';
export const SITE_NAME = 'Mac 软件周刊';
export const SITE_DESC = '每周三期，只推真正值得装的 Mac 工具。每一款都先在自己的 Mac 上装好用过，快多少、占多少内存、默认设置哪里会坑人，都写清楚。';

const ROOT = resolve(process.cwd(), '..');

export type Kind = 'CLI' | 'TUI' | 'GUI';

export const KIND_LABEL: Record<Kind, string> = {
  CLI: '命令行',
  TUI: '终端面板',
  GUI: '桌面软件',
};

export const KIND_DAY: Record<Kind, string> = {
  CLI: '周一',
  TUI: '周三',
  GUI: '周五',
};

export interface Tool {
  name: string;
  type: Kind;
  issue: string;
  brew: string;
  repo: string;
  url: string;
  stack: string;
  pricing: string;
  license: string;
  status: string;
}

export interface Issue {
  number: string;
  kind: Kind;
  title: string;
  fullTitle: string;
  date: string;
  summary: string;
  markdown: string;
  tools: Tool[];
  hasCover: boolean;
}

export const STATUS_LABEL: Record<string, string> = {
  active: '正常',
  stale: '一年未更新',
  archived: '已归档',
  paid_changed: '已转付费',
  closed_source: '已闭源',
};

export function withBase(path = '') {
  return `${BASE}/${path.replace(/^\//, '')}`;
}

export function loadTools(): Tool[] {
  return JSON.parse(readFileSync(resolve(ROOT, 'data/tools.json'), 'utf8'));
}

/** 正文里的相对链接都是按 GitHub 写的，这里换成网站地址 */
function rewriteLinks(md: string, prefix: string) {
  return md
    .replace(/\]\(\.\.\/media\//g, `](${prefix}/media/`)
    .replace(/\]\((\d{3,})\.md\)/g, `](${prefix}/issues/$1/)`)
    .replace(/\]\(\.\.\/INDEX\.md\)/g, `](${prefix}/tools/)`)
    .replace(/\]\(\.\.\/README\.md\)/g, `](${prefix}/)`)
    .replace(/\]\(\.\.\/(tapes|data|scripts)\//g, `](${REPO}/blob/main/$1/`);
}

const md = new Marked({ gfm: true });

/** 给正文渲染成 HTML。absolute 为 true 时链接带完整域名（RSS 用） */
export function renderIssue(issue: Issue, absolute = false) {
  const prefix = absolute ? `${ORIGIN}${BASE}` : BASE;
  return md.parse(rewriteLinks(issue.markdown, prefix)) as string;
}

export function loadIssues(): Issue[] {
  const tools = loadTools();
  const dir = resolve(ROOT, 'issues');
  return readdirSync(dir)
    .filter((f) => /^\d{3,}\.md$/.test(f))
    .sort()
    .reverse()
    .map((file) => {
      const raw = readFileSync(resolve(dir, file), 'utf8');
      const [first, ...rest] = raw.split('\n');
      const m = first.match(/^# Issue #(\d+) \[(CLI|TUI|GUI)\] (.+)$/);
      if (!m) throw new Error(`${file} 标题格式不对`);
      const [, number, kind, title] = m;
      const body = rest.join('\n').trim();
      const date = body.match(/(\d{4}-\d{2}-\d{2})/)?.[1] ?? '';
      // 摘要取快照行之后的第一段正文
      const paras = body
        .split(/\n{2,}/)
        .map((p) => p.trim())
        .filter((p) => p && !p.startsWith('>') && !p.startsWith('|') && !p.startsWith('#') && !p.startsWith('`') && !p.startsWith('!'));
      const lead = paras.find((p) => p.length >= 40 && !p.startsWith('欢迎')) ?? paras[0] ?? '';
      const summary = lead
        .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
        .replace(/[`*]/g, '')
        .slice(0, 140);
      return {
        number,
        kind: kind as Kind,
        title,
        fullTitle: `#${number} ${title}`,
        date,
        summary,
        markdown: body,
        tools: tools.filter((t) => t.issue === number),
        hasCover: existsSync(resolve(process.cwd(), 'public/og', `${number}.png`)),
      };
    });
}
