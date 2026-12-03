# mitmproxy-zh

[mitmproxy](https://github.com/mitmproxy/mitmproxy) 的 **mitmweb Web 界面中文分支**，基于上游 **v12.3.1**。

只翻译界面，不动代理内核：抓包、改写、replay、TLS 解密等行为与上游完全一致，后续跟随上游升级时中文层可以单独迁移。

## 中文化范围

| 区域 | 状态 |
| --- | --- |
| 顶栏、菜单、模式切换 | 已中文化 |
| 流量列表（列名、右键菜单、关键字过滤提示） | 已中文化 |
| 请求详情（Overview、Headers、Body、Messages） | 已中文化 |
| 选项面板 `/options`（含每个选项的说明文字） | 已中文化 |
| 状态栏、对话框、确认提示、Toast | 已中文化 |
| Web 访问密码页（403） | 已中文化 |

未收录的词条自动回退英文，不会出现空白或乱码。

## 本地化实现

核心在 `web/src/js/l10n/`：

- `i18n.ts` —— 导出 `t(text, vars?)` 与 `tOptionHelp(help)`。查表顺序：精确匹配 → 折叠空白后匹配 → 正则模式（处理「3 flows selected」这类动态文案）→ 回退原文。`normalize()` 统一 `&nbsp;`、`&apos;`、不换行空格与连续空白，模板里的空白差异不会导致漏译。
- `zh.ts` —— 界面词条表。
- `zhOptions.ts` —— `/options` 里每个选项的 help 原文 → 中文。

组件侧只把裸字符串包成 `t(...)`，例如把 `<option>Mode</option>` 改成 `<option>{t("Mode")}</option>`。新增词条加进 `zh.ts` 即可，不用改组件。

## 安装运行

需要 Python ≥ 3.12。

```bash
uv sync
uv run mitmweb     # Web 界面，默认 http://127.0.0.1:8081
uv run mitmdump    # 命令行版本
uv run mitmproxy   # 终端 TUI
```

首次使用需信任 mitmproxy 的 CA：让设备代理指向本机，然后访问 `http://mitm.it` 下载并安装证书。

## 构建 Web 界面

前端源码在 `web/`，`web/vite.config.ts` 的 `outDir` 指向上游的 `mitmproxy/tools/web/`：

```bash
cd web
pnpm install
pnpm exec vite build
```

构建会重写 `mitmproxy/tools/web/index.html` 里 `static/index-<hash>.js` 的引用，文件名每次构建都会变。

## 与上游同步

```bash
git remote add upstream https://github.com/mitmproxy/mitmproxy.git
git fetch upstream --tags
git merge upstream/main
```

冲突基本集中在 `web/src/` 的组件文案，以及 `mitmproxy/tools/web/` 的构建产物——后者重新构建覆盖即可。

## 许可

上游采用 MIT 许可，原始版权归 Aldo Cortesi 与 mitmproxy 贡献者所有（见 [LICENSE](./LICENSE)）。本分支的翻译与改动同样以 MIT 发布。

上游项目：https://github.com/mitmproxy/mitmproxy

## 免责声明

仅供你拥有或已获得明确授权的系统、应用与流量做调试、测试与安全评估。不得用于未授权的拦截、窃听或数据获取。