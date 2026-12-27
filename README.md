# Skill Hub 1.3

在 Windows 本机浏览 Codex 的技能、插件和 MCP 服务。按任务搜索中文示例，选择采集、调试、排版等具体场景，替换提示词中的【参数】后复制到 Codex。

[中文使用指南](使用指南.md) · [场景核对清单](场景核对清单.md)

![Skill Hub 首页示意图](首页预览.png)

## 运行

需要 Windows、Python 3.11 和已配置的 Codex。请确认终端可以运行 codex.exe 或已安装 Codex Windows 应用。进入仓库目录，用 PowerShell 执行以下命令。

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -X utf8 hub.py
```

浏览器会打开 http://127.0.0.1:48627/ 。关闭网页后服务仍会运行，可在「本地设置」停止。页面只监听本机。已有 app.js，日常使用无需安装 Node.js。

## 实现与复核

- hub.py 调用 Codex CLI 和 app-server 读取目录。plugins.py 读取插件清单，并在用户确认后为支持的插件切换启用状态。
- sync_catalog.py 在页面可见时检查本地目录变化。同步不会自动下载技能。
- guide.txt、scenes.txt 和 approved.json 保存中文说明、场景和已核对指纹。scenarios.py 按规则匹配随附文档。技能版本变化、说明缺失或校验未通过时，部分场景会标记待核对。
- 前端源文件为 app.tsx、PluginLibrary.tsx 和 style.css。安装 Node.js 22 或更高版本后执行 npm ci 和 npm run build 重新构建。用 python -B test_catalog.py 检查场景表。
- 技能管家是可选配套技能。将 skill-manager.md 复制到用户技能目录下的 skill-manager/SKILL.md，并将其中的项目目录占位符换成实际路径。请勿覆盖已有自定义版本。

## 数据边界

本仓库包含管理中心代码与模板，不包含所列第三方技能本体、访问令牌、Codex 用户配置或个人数据库。实际数量取决于当前机器。收藏、备注和自定义模板存储在 %LOCALAPPDATA%\SkillHub\hub.sqlite。导出的备份含明文个人资料，请勿提交。

前端依赖的许可见 [第三方声明](THIRD_PARTY_NOTICES.md)。
