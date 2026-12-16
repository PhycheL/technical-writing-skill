# 运行环境

出图、检查、截图标注、压平都要用 Playwright 驱动本机 Chrome。只生成 HTML 的 `gen-figure.mjs`、`gen-layers.mjs` 不用浏览器。

## 要装什么

| 软件 | 说明 | 试过的版本 |
|---|---|---|
| Node | 脚本都是 ES 模块 | 24.21.0 |
| playwright-core | 只装库，不下载浏览器 | 1.65.2 |
| Chrome | 本机安装的那一个 | 158.0.8127.108 |

playwright-core 装在系统临时目录下的 `figure-playwright`，没设 `FIGURE_PLAYWRIGHT_DIR` 时脚本会自己找到它：

```text
npm install playwright-core --prefix <系统临时目录>/figure-playwright --cache <系统临时目录>/figure-playwright/npm-cache
```

`--cache` 用来绕开用户级 npm 缓存的权限问题。脚本找不到时，报错里给出的就是这条命令，路径已经填好，照做后重跑原来的命令。

## 脚本怎样找 Playwright

各脚本共用 `scripts/lib/launch-browser.mjs`，按下面的次序找 playwright 或 playwright-core，找到第一个就用：

1. 设了环境变量 `FIGURE_PLAYWRIGHT_DIR` 时，找它指向的目录；没设时，找系统临时目录下的 `figure-playwright` 与 `/tmp/figure-playwright`。设了变量就不找这两个目录，变量指错了也不会退回去找它们；
2. 当前目录；
3. 当前目录下一级的各子目录（不进以点开头的目录与 node_modules）。

每个目录按 Node 的规则连同上级目录的 node_modules 一起找。都找不到时，报错列出找过的地方和安装命令。

## 两个环境变量

- `FIGURE_PLAYWRIGHT_DIR`：playwright-core 装在别处时，指向那个目录。装在系统临时目录下的 `figure-playwright` 时不用设。
- `FIGURE_BROWSER_CHANNEL`：本机没有 Chrome 时换浏览器通道，如 `msedge`、`chromium`。缺省是 `chrome`。

## 找不到时各脚本怎样结束

- `render-figures.mjs`、`check-layers.mjs`：打印找过的地方和安装命令，退出码 2。
- `gen-composition.mjs`、`gen_gantt.mjs`：HTML 已经写出，截图前停下，打印同样的说明，退出码 1。加 `--no-png` 时不开浏览器，只出 HTML 和尺寸估算。
- `export-html-to-svg.mjs`、`shot.mjs`：抛出同样的说明，退出码 1。

## 视口与倍率

| 脚本 | 视口 | 倍率 |
|---|---|---|
| `render-figures.mjs` | 1600×1200 | 2 |
| `check-layers.mjs` | 1400×1000 | `--scale`，缺省 2 |
| `gen-composition.mjs`、`gen_gantt.mjs` | 画布宽高各加 60 | 2 |
| `export-html-to-svg.mjs` | 1600×1200 | 2 |
| `shot.mjs` | 缺省 1440×900，`launch()` 可改 | 缺省 2 |
