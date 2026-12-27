<!-- auto-mas:i18n
{"display_name_i18n":{"de_DE":"StarRailCopilot-Adapter","sv_SE":"StarRailCopilot-adapter","zh_TW":"SRC 專項","zh_CN":"SRC 专项","en":"StarRailCopilot adapter","ja":"StarRailCopilot アダプター"},"description_i18n":{"de_DE":"Startet StarRailCopilot für Konten, bearbeitet Konfigurationen und stellt Sicherungen wieder her.","sv_SE":"Kör StarRailCopilot för konton, redigera konfigurationer och återställ säkerhetskopior.","zh_TW":"使用 SRC 執行星穹鐵道託管、編輯帳號配置和恢復備份。","zh_CN":"使用 SRC 执行星穹铁道托管、编辑账号配置和恢复备份。","en":"Run StarRailCopilot accounts, edit configurations and restore backups.","ja":"StarRailCopilot の実行、設定編集、バックアップの復元を行います。"},"tags_i18n":{"de_DE":["Star Rail","Skriptadapter"],"sv_SE":["Star Rail","Skriptadapter"],"zh_TW":["星穹鐵道","腳本轉接"],"zh_CN":["星穹铁道","脚本适配"],"en":["Star Rail","Script adapter"],"ja":["スターレイル","スクリプト"]}}
-->

<h1 align="center">AUTO-MAS · SRC 专项</h1>

<p align="center">在模拟器上使用 StarRailCopilot 托管《崩坏：星穹铁道》。</p>

<p align="center">
  <a href="https://github.com/AUTO-MAS-Project/auto-mas-plugin-script-src/stargazers"><img alt="Stars" src="https://img.shields.io/github/stars/AUTO-MAS-Project/auto-mas-plugin-script-src?style=flat-square"></a>
  <a href="https://github.com/AUTO-MAS-Project/auto-mas-plugin-script-src/forks"><img alt="Forks" src="https://img.shields.io/github/forks/AUTO-MAS-Project/auto-mas-plugin-script-src?style=flat-square"></a>
  <a href="https://github.com/AUTO-MAS-Project/auto-mas-plugin-script-src/commits/main"><img alt="最近提交" src="https://img.shields.io/github/last-commit/AUTO-MAS-Project/auto-mas-plugin-script-src?style=flat-square"></a>
  <a href="https://github.com/AUTO-MAS-Project/auto-mas-plugin-script-src/graphs/contributors"><img alt="贡献人数" src="https://img.shields.io/github/contributors/AUTO-MAS-Project/auto-mas-plugin-script-src?style=flat-square"></a>
  <a href="https://github.com/AUTO-MAS-Project/auto-mas-plugin-script-src/actions/workflows/ci.yml"><img alt="CI" src="https://img.shields.io/github/actions/workflow/status/AUTO-MAS-Project/auto-mas-plugin-script-src/ci.yml?style=flat-square"></a>
  <a href="https://pypi.org/project/auto-mas-src-adapter/"><img alt="PyPI" src="https://img.shields.io/pypi/v/auto-mas-src-adapter?style=flat-square"></a>
  <a href="https://github.com/AUTO-MAS-Project/auto-mas-plugin-script-src/blob/main/LICENSE"><img alt="许可证" src="https://img.shields.io/github/license/AUTO-MAS-Project/auto-mas-plugin-script-src?style=flat-square"></a>
</p>

<!-- maintainers:start -->
**主要负责人**　[@DLmaster361](https://github.com/DLmaster361)
<!-- maintainers:end -->

## 功能介绍

同一托管下的多个《崩坏：星穹铁道》账号共用选定的模拟器实例。你可以从账号页进入 SRC 原生界面编辑任务，或从备份恢复配置。升级到插件版后，原来的账号与备份仍可使用。

## 首次使用

1. 在插件中心安装并启用 SRC 专项。仍内置 SRC 的旧宿主需要先升级到支持插件版 SRC 的版本。
2. 新建托管，选择已安装的 StarRailCopilot 目录和模拟器实例。
3. 从账号页打开脚本设置，按当前配置来源编辑任务并保存。先执行一次，确认使用了正确的账号。

### 云游戏安卓端

使用国服官服云游戏时，在账号对应的 SRC 配置中选择「云游戏安卓端」，先在模拟器里登录云游戏，再将 AUTO-MAS 的账号 ID 留空。托管会沿用云游戏当前登录的账号，跳过普通安卓客户端的更新检查和自动切号。使用共享配置的账号会共用客户端选择，需要混用两种客户端时请使用独立配置。

## 问题反馈

遇到问题或有功能建议，请前往 [AUTO-MAS 主仓 Issues](https://github.com/AUTO-MAS-Project/AUTO-MAS/issues) 反馈。

## 参与贡献

先阅读[插件开发与调试](https://doc.auto-mas.top/developer/plugins/fundamentals/develop.html)。插件源码位于 [src](https://github.com/AUTO-MAS-Project/auto-mas-plugin-script-src/tree/main/src)，SDK 和第三方依赖见 [pyproject.toml](https://github.com/AUTO-MAS-Project/auto-mas-plugin-script-src/blob/main/pyproject.toml)。历次更新见[更新日志](https://github.com/AUTO-MAS-Project/auto-mas-plugin-script-src/blob/main/CHANGELOG.md)。

<details>
<summary>开发、测试与发布说明</summary>

开发时将本仓库克隆到配套宿主的 `plugins/src_adapter`，通过插件中心加载。测试时设置 `AUTO_MAS_HOST_SOURCE` 指向宿主检出目录，用宿主的 Python 3.12 环境运行 `python -m pytest tests`。

发布由 AUTO-MAS-Project 的 `publish.yml` 使用 `pypi` 环境与同组织的 PyPI Trusted Publisher 完成。只有匹配包版本的发布标签会上传分发包。

### 发布验收

CI、演练和发布按插件声明的 `auto-mas-core` 依赖匹配主仓 SDK 标签。手动运行 `publish.yml` 可在 Windows 和 Linux 上严格验收，不会上传 PyPI。

</details>

## 关于

### 特别鸣谢

- 感谢 [StarRailCopilot](https://github.com/LmeSzinc/StarRailCopilot) 开发者提供任务调度和原生配置界面。

### 贡献者

感谢以下贡献者对本项目做出的贡献

<a href="https://github.com/AUTO-MAS-Project/auto-mas-plugin-script-src/graphs/contributors">

  <img src="https://contrib.rocks/image?repo=AUTO-MAS-Project/auto-mas-plugin-script-src" />

</a>

### Star History

[![仓库 Star 趋势](https://api.star-history.com/chart?repos=AUTO-MAS-Project/auto-mas-plugin-script-src&type=date)](https://www.star-history.com/?repos=AUTO-MAS-Project/auto-mas-plugin-script-src&type=date)

### 官方社区

欢迎加入 AUTO-MAS 项目组官方社群！

- QQ 交流群：[957750551](https://qm.qq.com/q/bd9fISNoME)
- QQ 开发者交流群：[1094208135](https://qm.qq.com/q/MJYbfjwScM)
- Telegram：[@AUTO_MAS_top](https://t.me/AUTO_MAS_top)
