# iss_pc-ZH — inFAMOUS Second Son 原生 PC 移植版（简体中文汉化）

> **这是个人汉化分支，不是官方项目。** 上游项目：[HayatoG/iss_pc](https://github.com/HayatoG/iss_pc)（GPL-2.0）。
> 本仓库基于官方 **Beta 2026.11.24（161f2b9）** 制作，只改动用户可见文字与必要的界面显示代码，不改动任何功能逻辑。
> 上游作者：**HayatoG**（YouTube [@hayatog-dev](https://www.youtube.com/@hayatog-dev)）· 联合开发：sunnyGeezy。

---

## 这是什么

**inFAMOUS Second Son**（PS4，CUSA00223，本体 1.00 + 1.07 更新）在 PC 上运行，**不使用 CPU 模拟器**：
游戏原始代码直接在处理器上原生执行，PS4 系统被重新实现，GPU 指令翻译为 Vulkan。
本项目与 The Last Guardian、Gravity Rush 2 的移植版共用同一套核心。

> **本项目不附带任何游戏文件。** 要游玩，你需要从自己的 PS4 导出的游戏本体与更新。

## 汉化范围

| 内容 | 状态 |
|---|---|
| 启动器主界面（开始游戏、画面、操作、支持、更新、存档与数据、奖杯、模组、高级、修复页签） | ✅ 全部简体中文（601 条界面文案 + QML 内联文字） |
| 弹窗、提示、警告、错误信息、悬停提示 | ✅ 全部简体中文 |
| 手柄图文指南页面的全部文字（Xbox / Switch Pro / 8BitDo） | ✅ 全部简体中文 |
| “支持”页面的已知问题标题与说明 | ✅ 全部简体中文 |
| 语言切换与系统语言自动识别 | ✅ 新增 `ZH-CN` 按钮（右下角循环切换 PT-BR → EN-US → ZH-CN），系统为中文时自动使用中文 |
| “修复 / 高级”页面中每个技术开关的说明文字 | ⚠️ 保留英文（见下方“已知问题”） |
| 奖杯名称与获得条件 | ⚠️ 保留原文（来自游戏自身数据） |
| 游戏内 F1 菜单、控制台日志 | ⚠️ 保留英文（属于游戏与引擎内部输出） |
| 旧版 Tk 启动器 | ⚠️ 保留原状（本版使用 Qt 启动器） |

## 如何取得可运行版本

本仓库的 Windows / Linux 版本由 **GitHub Actions 在云端编译**，本机无需任何编译环境。

**方式一：Release（推荐）** — 打开仓库右侧 **Releases**，进入最新一条 `iss_pc-ZH 2026.11.24 (...)`，
在 **Assets** 中下载：

- `iss_pc-ZH-2026.11.24-<commit>-windows-x86_64.zip`
- `iss_pc-ZH-2026.11.24-<commit>-linux-x86_64.tar.gz`
- `SHA256SUMS`（校验用：`sha256sum -c SHA256SUMS`）

**方式二：Actions Artifacts** — 打开 **Actions → `zh-cn-build`**，点最新一次 `success` 的运行，
在页面底部 **Artifacts** 区域下载同名的两个包。

解压后运行 `inFAMOUS Second Son.exe`（Linux 为 `inFAMOUS Second Son`）。

手动重新编译：**Actions → zh-cn-build → Run workflow**（分支选 `main`）。
勾选 `Rebuild even when main already matches the payload` 可在源码无变化时强制重建；
不勾选时，若 `main` 已与汉化内容一致，工作流只做校验并跳过编译，不会重复消耗构建配额。

> **关于包内 `VERSION` 文件**：内容形如 `v2026.11.29-ba1ba66`，它由上游 `packaging/*/package.sh`
> 用**打包时的 UTC 日期**加**构建所用 commit** 生成，反映的是构建时间，**不是**源码基线版本。
> 真正的源码基线始终是 **beta-2026.11.24（161f2b9）**，`localize` 阶段会把源码树强制对齐到该提交。

## 首次使用

1. 解压到任意你有写入权限的目录（不要放在 `C:\Program Files` 下）。
2. 启动器 → **开始游戏** → **选择游戏文件夹**，指向含 `eboot.bin` 的目录（你自己的 dump）。
3. 语言：默认按系统语言，中文系统自动为简体中文。若显示英文，点右下角语言按钮切到 **ZH-CN**。
   也可以在 `user/tlg.ini` 中设置 `ui_language = zh_CN`（取值：`auto` / `pt_BR` / `en_US` / `zh_CN`）。
4. 手柄 / 键鼠映射、画面预设等与官方版完全一致。

## 汉化实现方式（便于核对与维护）

- 界面文案集中在 `port/launcher/qt/i18n/strings.json`（原文件**未改动**），中文词条写入新文件
  `port/launcher/qt/i18n/zh_CN.json`（键 = 原键名；另含数据表英文字符串到中文的映射）。
- `port/launcher/qt/logic.py`：新增 `load_zh()`、`system_is_chinese()`、`is_chinese()`，
  `Translator` 增加 `zh()` / `pick()`；中文缺失时回退英文，**任何一条漏翻都不会让界面出错**。
- `port/launcher/qt/backend.py`、`support.py`：语言判定与数据表取词改为三语感知。
- `port/launcher/qt/qml/Launcher/Theme.qml`：新增 `tri(en, pt, zh)`，替换原 QML 内的双语三元表达式。
- 未改动：函数名、变量、配置键、`tlg.ini` 格式、命令行参数、API、文件名、目录结构、EXE/DLL 名称、
  第三方组件调用方式、游戏启动流程。配置文件与原版**完全兼容**（原版可读本版生成的 `tlg.ini`，反之亦然）。

## 已知问题 / 未测试内容

- **“修复”与“高级”页面里单个开关的说明仍是英文**：这些是引擎环境变量级开关（如 `TLG_*`、`BP09`），
  说明文字为技术细节，误译风险高于收益，故保留英文。页面标题、分组、状态标签、按钮均为中文。
- **奖杯名称与“获得方法”仍是英文**：来自游戏自身奖杯数据。界面其他部分（计数、状态、筛选）为中文。
- **手柄指南配图**为官方英文/葡文图片（图片内的文字不随界面语言变化）；图外的说明文字为中文。
- **游戏内 F1 菜单**为引擎绘制，仍是英文。
- **未做实际游戏运行测试**：云端只验证启动器（`--selftest`，含中文界面渲染）与编译产物；
  进入游戏后的功能需要真实 PS4 dump 与显卡环境，本仓库未测试。
- **Linux 版中文显示依赖系统已安装中文字体**（如 Noto Sans CJK）。Windows 版使用系统自带微软雅黑，无需额外安装。

## 许可证与声明

- 本分支遵循上游 **GPL-2.0**（见 `port/LICENSE`），保留原 Git 历史、版权声明与第三方 NOTICE。
- inFAMOUS 为 Sony Interactive Entertainment / Sucker Punch Productions 的商标；本项目与二者无关，不分发任何游戏代码、文件或美术资源。
- 仅供个人学习与自用，不参与官方项目贡献。

## 上游

- 官方仓库：[https://github.com/HayatoG/iss_pc](https://github.com/HayatoG/iss_pc)
- 本分支对应的发布：[beta-2026.11.24-161f2b9](https://github.com/HayatoG/iss_pc/releases/tag/beta-2026.11.24-161f2b9)
