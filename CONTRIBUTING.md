# 投稿与编辑流程

[返回周刊](README.md)

## 投稿

点 [New Issue](https://github.com/woodti/mac-weekly/issues/new/choose) 选“推荐或自荐软件”，填名称、类型、一句话亮点和安装方式即可。自荐、赞助和返佣关系请如实勾选。纠错可以直接提 PR。

## 每周节奏

| | 周一 [CLI] | 周三 [TUI] | 周五 [GUI] |
| --- | --- | --- | --- |
| 体量 | 3~4 款 | 只精讲 1 款 | 3~4 款 |
| 内容 | `brew install` + 常用命令 | 动图 + 按键速查 + 实战场景 | 解决什么痛点 + 收费模式 |
| 配图 | 终端截图或 VHS 动图 | VHS 动图 | 统一风格的实测截图 |

周末一次写好下周三期，平时只需按时发布。本地或私有分支里常备 3 期不依赖时效的存稿，忙的那周直接顶上，保证不断更。

## 选题来源

- [Hacker News Show HN](https://hn.algolia.com/?query=Show%20HN%20macOS&dateRange=pastWeek&sort=byPopularity)，或订阅 `https://hnrss.org/show?q=macOS&points=50`
- Reddit [r/macapps](https://www.reddit.com/r/macapps/)、[r/commandline](https://www.reddit.com/r/commandline/)
- GitHub Trending 的 Swift（GUI）、Rust / Go（CLI、TUI）榜
- [Terminal Trove](https://terminaltrove.com/)（CLI、TUI）、[MacMenuBar](https://macmenubar.com/)、Product Hunt（GUI）
- [GitHubDaily Issues](https://github.com/GitHubDaily/GitHubDaily/issues)、V2EX `/go/macos` 和 `/go/share`
- [Homebrew Cask 最近合并的 PR](https://github.com/Homebrew/homebrew-cask/pulls?q=is%3Apr+is%3Amerged)

推荐前先在[工具总索引](INDEX.md)里搜一下，避免重复。

## 写一期

1. 生成草稿：`python3 scripts/weekly.py draft 004 CLI`（专场填 CLI、TUI 或 GUI），草稿在 `drafts/`，不会提交。
2. 把官方链接和 README 交给 AI 填初稿，提示词见下方。
3. 自己做三件 AI 做不了的事：真机装一遍跑一遍、截一张干净的图、写一句实话短评（适合谁、一个缺点、不装时的替代办法）。没实测的写“编辑短评”，并在快照行注明“资料选编”。
4. 定稿移到 `issues/`，标题格式固定为 `# Issue #004 [CLI] 标题`。
5. 把工具追加到 `data/tools.json`，然后更新 README 的“最新一期”和“往期目录”。
6. 运行 `python3 scripts/weekly.py index` 和 `python3 scripts/weekly.py check`。
7. 更新网站：在 `site/` 里先运行 `swift scripts/make-og.swift` 生成分享卡片，再运行 `npm run deploy`。网站直接读 `issues/` 和 `data/tools.json`，不用另写内容。
8. 推送后运行 `python3 scripts/weekly.py release 004`，执行它打印的命令发 Release，Watch 了 Releases 的读者会收到邮件。

### AI 初稿提示词

> 按 issues/ 下同专场文章的格式填写这份草稿。每款写清它解决什么问题、安装命令和两三条能直接复制运行的常用命令。用说话的口吻写成完整的句子，少用加粗小标题和“附 A、B 和 C”这类清单句，不用“神器”“起飞”之类的词。链接只用官方来源。实测数字和使用体验留空给我填，不要编造任何体验和测试结果。TUI 期补上按键速查表。最后列出需要我核对的地方。

### tools.json 字段

| 字段 | 说明 |
| --- | --- |
| `type` | `CLI` / `TUI` / `GUI` |
| `issue` | 首次推荐的期号，如 `004` |
| `brew` | Homebrew 包名，GUI 会自动加 `--cask` |
| `pricing` | 开源免费、免费、买断 $19、订阅 $5/月 等 |
| `status` | `active` 正常、`stale` 一年未更新、`archived` 已归档、`paid_changed` 已转付费、`closed_source` 已闭源 |

## 图片和动图

- 动图尽量别直接提交进仓库。把图拖进任意一条 Issue 的编辑框，GitHub 会生成 `user-attachments` 链接，正文里引用这个链接即可。
- VHS 演示统一引用 `tapes/_style.tape` 里的尺寸、字体和主题。录制时用临时家目录，避免露出个人路径：

```sh
studio=$(mktemp -d)
cp -R demo tapes "$studio/"
(cd "$studio" && HOME="$studio" vhs tapes/002.tape)
echo "$studio/002.gif"
```

`demo/` 里的 SQL 只是录制素材，不连数据库。

## 状态巡检

每月 1 日北京时间 10:17 自动运行，也可以在 Actions → Mac Weekly 手动运行，或本地执行 `python3 scripts/weekly.py audit`。发现归档、一年没推送、许可变化或主页打不开时，会自动开一条“月度工具状态巡检” Issue。

确认后改 `data/tools.json` 里的 `status`，重新生成索引。旧文正文不改写，只在对应段落开头加一行提示：

```markdown
> [!WARNING]
> 该软件已于 2027 年转为订阅制，可以考虑 [替代软件](链接)。
```

涨价和闭源要看官方公告，API 判断不了。知名软件突然收费时，可以顺势出一期平替加餐。
