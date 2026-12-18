# 常见问题

[返回周刊](README.md)

## 打开软件提示“已损坏，无法打开”或“无法验证开发者”

很多独立开发的免费软件没有做苹果签名和公证，从网上下载后会被 macOS 拦下。确认软件来自官方渠道后，有两种办法：

1. 在“系统设置 → 隐私与安全性”底部找到被拦下的软件，点“仍要打开”。
2. 在终端移除下载隔离标记，再重新打开：
   ```sh
   xattr -cr /Applications/软件名.app
   ```

只对你信任的软件这么做。来源不明的安装包，被拦下是好事。

## `brew install` 和 `brew install --cask` 有什么区别

Homebrew 里命令行工具叫 Formula，桌面软件叫 Cask。周刊里 GUI 软件统一写成 `brew install --cask 软件名`，一眼能看出装的是桌面应用，也能避开和同名命令行工具撞车。不确定某个软件在不在官方库，先跑 `brew search 软件名`。

## 第三方仓库的软件怎么装

还没进 Homebrew 官方库的软件，通常放在作者自己的 Tap 里，要带上前缀：

```sh
brew install 作者名/tap/软件名
```

## 推荐过的软件后来收费或停更了

正文保留发刊时的体验，后续变化记在[工具总索引](INDEX.md)的状态列。发现变化欢迎[提交状态反馈](https://github.com/woodti/mac-weekly/issues/new/choose)。
