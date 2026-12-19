# Cling 简体中文翻译（Cling zh-Hans）

为 macOS 文件搜索工具 [Cling](https://lowtechguys.com/cling) 提供的非官方简体中文翻译。

本仓库只包含翻译文本、校验脚本和安装脚本，不包含 Cling 程序本身。

- 适用版本：Cling 3.7.5（macOS 14+，2025-12 在本机验证）
- 加载方式：基于 [Limba 协议](https://github.com/FuzzyIdeas/LimbaKit/blob/main/PROTOCOL.md)，译文放在 App 包之外，**不修改 App 本体，不影响代码签名，App 更新后仍然保留**
- 覆盖范围：`Localizable` 1322 条 + `Lowtech` 114 条，共 1436 条可翻译字符串（含 41 条复数规则）；14 条品牌名与符号（`Cling`、`Cling Pro`、`Pro`、`Everything`、`MCP`、`Tailscale`、修饰键符号等）按 Limba 清单保持原文

## 安装

```bash
git clone https://github.com/Yxuan18/cling-zh-hans.git
cd cling-zh-hans
./install.sh
```

`install.sh` 会：

1. 把 `translations/zh-Hans.lproj/` 复制到 `~/Library/Application Support/Limba/com.lowtechguys.Cling/zh-Hans.lproj/`
2. 执行 `defaults write com.lowtechguys.Cling LimbaLanguage zh-Hans`
3. Cling 正在运行时重启它

安装后打开 Cling 的 **设置 → 通用 → 语言**，下拉列表里会出现「简体中文」（语言菜单会用各语言自己的名称显示，内置英文显示为 English）。

### 手动安装（不运行脚本）

```bash
mkdir -p "$HOME/Library/Application Support/Limba/com.lowtechguys.Cling"
cp -R translations/zh-Hans.lproj "$HOME/Library/Application Support/Limba/com.lowtechguys.Cling/"
defaults write com.lowtechguys.Cling LimbaLanguage zh-Hans
osascript -e 'tell application id "com.lowtechguys.Cling" to quit' >/dev/null 2>&1
open -b com.lowtechguys.Cling
```

## 切换回英文

在 **设置 → 通用 → 语言** 里选择 `English`；或执行：

```bash
defaults delete com.lowtechguys.Cling LimbaLanguage
```

## 卸载

```bash
./uninstall.sh
```

它会删除 `~/Library/Application Support/Limba/com.lowtechguys.Cling/zh-Hans.lproj/`，如果当前语言是 `zh-Hans` 则清除 `LimbaLanguage` 设置，并在 Cling 运行时重启它。译文删除后，App 会自动回退到内置英文。

## 工作原理

Cling 内置了 Low Tech Guys 的 [LimbaKit](https://github.com/FuzzyIdeas/LimbaKit)（MIT）。运行时在：

```
<Application Support>/Limba/<bundle id>/<language>.lproj/<Table>.strings
<Application Support>/Limba/<bundle id>/<language>.lproj/<Table>.stringsdict
```

查找翻译，使用 Apple 标准的 `.strings` / `.stringsdict` 格式，由 LimbaKit 复制到 App 自己临时的 staging 目录后加载。因为不改动 `/Applications/Cling.app` 里的任何文件，所以签名保持有效，升级 Cling 也不会丢失译文。Cling 更新后新增或改写的英文字符串在补译之前会回退显示英文。

- 协议文档：[Limba PROTOCOL（v2）](https://github.com/FuzzyIdeas/LimbaKit/blob/main/PROTOCOL.md)
- 官方翻译工具：[Limba](https://lowtechguys.com/limba)（可用来翻译其他 App 或生成其它语言）

## 仓库结构

```
cling-zh-hans/
├── translations/zh-Hans.lproj/   # 可直接安装的翻译文件
│   ├── Localizable.strings       # 普通字符串（键 → 中文）
│   ├── Localizable.stringsdict   # 复数规则（39 条）
│   ├── Lowtech.strings
│   ├── Lowtech.stringsdict
│   └── language.json
├── sources/                      # 翻译源：English 键 → 中文（JSON）
│   ├── Localizable.json
│   └── Lowtech.json
├── tools/build.py                # 生成 translations 并做格式校验
├── install.sh
├── uninstall.sh
└── LICENSE
```

## 修改译文 / 参与贡献

1. 编辑 `sources/Localizable.json` 或 `sources/Lowtech.json`（键是 Cling 的英文原串，值是中文译文）
2. 运行：

   ```bash
   python3 tools/build.py
   ```

   脚本会读取 Cling.app 内置的 String Catalog（`/Applications/Cling.app/Contents/Resources/Limba`），校验：

   - 格式占位符与源文本兼容（`%@`、`%lld`、`%1$@` 等，与 LimbaKit 的 `FormatSpecifiers` 规则一致）
   - 复数规则（`.stringsdict`）合法
   - 译文长度不超过 `app.json` 里的 `maxLength`

   校验通过后会重写 `translations/zh-Hans.lproj/` 下的四个表文件。

3. 运行 `./install.sh`，在 Cling 里直接看效果
4. 提交 PR

### Cling 升级之后

```bash
python3 tools/build.py --check
```

会列出缺少译文的键和多余（目录里已不存在 / 无需翻译）的键。把缺失的键补进 `sources/*.json` 再 build 即可。

其它用法：

```bash
python3 tools/build.py --check --strict   # 缺少译文也算失败（可用于 CI）
python3 tools/build.py --catalogs /path/to/Cling.app/Contents/Resources/Limba
```

## 翻译约定

- 保留原文不译：`Cling`、`Cling Pro`、`Pro`、`Everything`、`MCP`、`CLI`、`Spotlight`、`Finder`、`Tailscale`、`.fsignore`
- 采用 macOS 简体中文术语：
  `Home` → 个人，`Library` → 资源库，`Trash` → 废纸篓，`Quick Look` → 快速查看，`Open With` → 打开方式，`Get Info` → 显示简介，`Full Disk Access` → 完全磁盘访问权限，`System Settings` → 系统设置，`Folder` → 文件夹
- 动作词：`Copy` → 拷贝，`Paste` → 粘贴，`Save` → 存储，`Move to Trash` → 移到废纸篓
- 复数：中文只用 `.stringsdict` 的 `other` 形式（CLDR 中文无单复数区分）
- 占位符原样保留；语序不同时使用位置占位符（如 `%2$@`、`%1$lld`），不得改变参数类型

## 说明

- 本仓库是非官方社区翻译，与 Low Tech Guys 无关，不代表其立场或背书。
- Cling 及相关名称、图标、程序的权利归 Low Tech Guys 所有；本仓库只包含翻译文本、脚本与说明。
- 初版译文由 Claude（Anthropic）生成，并通过上述校验脚本检查；欢迎通过 Issue / PR 修订措辞或补充新版本字符串。
- 本仓库的脚本与译文以 MIT 许可证发布，见 [LICENSE](LICENSE)。

## English

Unofficial Simplified Chinese (`zh-Hans`) translation for [Cling](https://lowtechguys.com/cling) for macOS. It uses the [Limba protocol](https://github.com/FuzzyIdeas/LimbaKit/blob/main/PROTOCOL.md): translation files live in `~/Library/Application Support/Limba/com.lowtechguys.Cling/`, so the app bundle is never modified and updates keep working.

```bash
./install.sh     # installs the translation and selects zh-Hans
./uninstall.sh   # removes it and falls back to English
```

Translations are stored as key → text in `sources/*.json`; `python3 tools/build.py` regenerates and validates `translations/zh-Hans.lproj/`. Not affiliated with Low Tech Guys. MIT licensed.
