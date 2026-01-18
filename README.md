📋 项目名称：Gemini Legal Research Assistant (CLI)
这是一个基于 Google Gemini 最新 API (v1beta/v2026) 构建的轻量级命令行工具，专为法律专业人士和法学研究者设计。

它不仅是一个简单的聊天机器人，更是一个集成了网络穿透、配额自动管理和专业法律提示词工程的生产力工具。

✨ 核心功能 (Key Features)
🛡 智能模型回退 (Auto-Failover Strategy)

系统内置智能轮询机制，优先尝试逻辑最强的 gemini-2.5-pro。

一旦检测到配额不足 (429) 或权限问题 (404)，自动毫秒级切换至 gemini-2.0-flash 或 gemini-flash-latest，确保服务 100% 可用。

⚖️ 法律专用思维链 (Legal CoT)

预置“概念界定 -> 构成要件 -> 实务难点 -> 比较法视野”的专家级 System Instruction。

输出内容严谨、客观，符合法学论文与实务报告的规范。

🚀 原生代理支持 (Native Proxy Support)

专为复杂网络环境设计，支持通过 .env 配置本地 HTTP/SOCKS5 代理（如 1087 端口），解决 Connection Refused 问题。

🔒 隐私安全

敏感信息（API Key、代理地址）完全通过环境变量隔离，确保代码开源时的安全性。

🛠 技术栈 (Tech Stack)
Python 3.8+

Google GenAI SDK (2026 Latest)

Dotenv (环境配置管理)
