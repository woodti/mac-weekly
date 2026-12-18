# 投稿与编辑

[直接投稿](https://github.com/woodti/mac-weekly/issues/new/choose) 时，请写明一个能复现的使用场景、来源与限制。自荐、赞助和返佣关系要注明。纠错可以直接提 PR。

## 每周操作

1. 周一 CLI 选 3–4 款，周三 TUI 只讲一款，周五 GUI 选 3–4 款。可从 [Show HN](https://news.ycombinator.com/show)、[GitHubDaily 投稿](https://github.com/GitHubDaily/GitHubDaily/issues) 和读者反馈找候选。
2. 在仓库根目录执行 `python3 scripts/weekly.py draft 004 CLI`，生成本地草稿。将下方指令交给 Codex，附上官方链接和脱敏实测记录。
3. 复核价格、安装方法、权限和短评。将定稿移入 issues，更新 README 目录。把工具写入 data/tools.yaml，使用 YAML 兼容的 JSON 语法，Python 3.9+ 无需额外依赖。重复推荐沿用原条目。
4. 执行 `python3 scripts/weekly.py index` 和 `python3 scripts/weekly.py check`。提交前核对差异，特别是截图与动图。旧文保留发刊时的判断，状态变化在索引更新。

### 起草指令

> 按 issues 下同专场文章的语气改写指定草稿。用一个具体任务开头，每款写清适合谁、可复制的操作、一个限制和不用安装的替代方法。链接指向一手来源。把资料选编和本机实测分开，没有提供的结果不要编造。TUI 加按键顺序和预期画面。列出待核对项，只改草稿，不发布。

### 重录演示

安装 `brew install vhs yazi` 后，在仓库根目录运行以下命令。录制使用临时家目录和公开样例，检查画面后再替换 media/yazi.gif。大型素材建议使用 Release 附件。

```sh
studio=$(mktemp -d)
cp -R demo tapes "$studio/"
(cd "$studio" && HOME="$studio" vhs tapes/002.tape)
echo "$studio/002.gif"
```

### 巡检

每月 1 日北京时间 10:17 计划运行，也可在 Actions → Mac Weekly 手动运行，或本地执行 `python3 scripts/weekly.py audit`。查看运行摘要中的归档、超过一年无推送、许可标记变化和主页访问异常。出现异常时工作流标红，人工复查后再改索引。价格与闭源变化需要查阅官方公告，不能仅凭 API 判断。
