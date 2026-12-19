import rss from '@astrojs/rss';
import { loadIssues, renderIssue, ORIGIN, BASE, SITE_NAME, SITE_DESC } from '../lib/content';

export function GET() {
  const issues = loadIssues();
  return rss({
    title: SITE_NAME,
    description: SITE_DESC,
    site: `${ORIGIN}${BASE}/`,
    trailingSlash: true,
    customData: '<language>zh-CN</language>',
    items: issues.map((i) => ({
      title: `#${i.number} [${i.kind}] ${i.title}`,
      link: `${ORIGIN}${BASE}/issues/${i.number}/`,
      pubDate: i.date ? new Date(`${i.date}T08:00:00+08:00`) : undefined,
      description: i.summary,
      content: renderIssue(i, true),
      categories: [i.kind],
    })),
  });
}
