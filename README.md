
# MetaForge

<p align="center">
  <img src="docs/resources/MetaGPT-new-log.png" alt="MetaForge Logo" width="150px">
</p>

<p align="center">
  <b>基于 MetaGPT 的自然语言编程平台 | Natural Language Programming Platform Powered by MetaGPT</b>
</p>

<p align="center">
  <a href="https://opensource.org/licenses/MIT"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License: MIT"></a>
  <a href="https://github.com/geekan/MetaGPT"><img src="https://img.shields.io/badge/Powered%20by-MetaGPT-orange.svg" alt="Powered by MetaGPT"></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.9+-blue.svg" alt="Python 3.9+"></a>
  <a href="https://nextjs.org/"><img src="https://img.shields.io/badge/Next.js-14-black.svg" alt="Next.js 14"></a>
</p>

---

## ✨ 简介

MetaForge 是 [MGX.dev](https://mgx.dev/) 的开源复刻版本，一个基于 [MetaGPT](https://github.com/geekan/MetaGPT) 的 Web 应用。用户可以通过自然语言描述需求，由 AI Agent 团队（产品经理、架构师、工程师等）自动协作生成完整的代码项目。

> 🎯 **核心理念**: `Code = SOP(Team)` — 将软件公司的标准流程应用于 LLM Agent 团队

---

## 🚀 功能特性

### 核心功能
- 🤖 **多 Agent 协作** - Team Leader、Product Manager、Architect、Engineer 等角色协同工作
- 💬 **聊天式交互** - 通过自然语言描述需求，AI 团队自动生成代码
- 📡 **实时流式输出** - WebSocket 实时查看 Agent 工作进度
- 🔄 **多轮对话** - 支持追加需求修改已生成的项目

### 代码管理
- 📁 **代码预览** - 浏览生成的代码文件结构
- ✏️ **在线编辑** - Monaco Editor (VS Code 同款) 在线编辑代码
- 🎨 **项目预览** - iframe 中预览生成的 Web 项目
- 📦 **一键下载** - 打包下载项目 (ZIP 格式)

### 用户体验
- 📋 **项目模板** - 预设 React、Vue、API 服务、游戏等模板
- 📊 **进度可视化** - 实时显示生成进度和 Agent 状态
- 🔐 **用户认证** - 完整的登录/注册系统 (JWT)
- 🔗 **项目分享** - 生成分享链接，支持公开/私有模式
- 🏷️ **项目标签** - 为项目添加标签分类
- 🔍 **项目搜索** - 按名称/需求搜索项目

### 智能交互
- ❓ **Agent 提问** - Agent 在需求模糊时主动向用户提问
- ⏱️ **超时处理** - 问题等待超时后自动使用默认值
- 🔄 **错误重试** - 生成失败时支持一键重试

---

## 🛠️ 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| **后端** | FastAPI | 高性能异步 Web 框架 |
| | WebSocket | 实时双向通信 |
| | SQLite + aiosqlite | 异步轻量级数据库 |
| | MetaGPT | 多 Agent 协作框架 |
| | Pydantic | 数据验证和序列化 |
| | python-jose | JWT 认证令牌 |
| **前端** | Next.js 14 | React 框架 (App Router) |
| | TypeScript | 类型安全 |
| | Tailwind CSS | 原子化 CSS |
| | Monaco Editor | VS Code 同款编辑器 |
| | Lucide React | 图标库 |

---

## 📦 快速开始

### 前置条件

- Python 3.9+
- Node.js 18+
- pnpm (推荐) 或 npm
- 有效的 LLM API Key (OpenAI / Azure / 其他兼容 API)

### 1. 克隆仓库

```bash
git clone https://github.com/zephyrflow97/MetaForge.git
cd MetaForge
```

### 2. 配置 LLM

创建 `config/config2.yaml` 配置文件：

```yaml
llm:
  api_type: "openai"  # 或 azure / ollama / groq 等
  model: "gpt-4-turbo"  # 或 gpt-3.5-turbo
  base_url: "https://api.openai.com/v1"
  api_key: "YOUR_API_KEY"
```

### 3. 安装后端依赖

```bash
# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
pip install -r mgx_clone/backend/requirements.txt
```

### 4. 安装前端依赖

```bash
cd mgx_clone/frontend
pnpm install
```

### 5. 启动服务

**方式一：使用启动脚本**

```bash
cd mgx_clone/scripts
./start.sh
```

**方式二：分别启动**

```bash
# 终端 1 - 后端
source .venv/bin/activate
cd mgx_clone/backend
python -m uvicorn main:app --reload --port 8000

# 终端 2 - 前端
cd mgx_clone/frontend
pnpm dev
```

### 6. 访问应用

打开浏览器访问 **http://localhost:3000**

---

## 🏗️ 项目结构

```
mgx-clone/
├── config/                     # 配置文件
│   └── config2.yaml            # LLM 配置
├── metagpt/                    # MetaGPT 核心库
├── mgx_clone/                  # MGX Clone 源代码
│   ├── backend/                # 后端服务
│   │   ├── api/                # API 路由
│   │   ├── core/               # 核心模块 (认证/配置)
│   │   ├── services/           # 业务服务
│   │   ├── storage/            # 数据库操作
│   │   └── main.py             # FastAPI 入口
│   ├── frontend/               # 前端应用
│   │   ├── app/                # Next.js App Router
│   │   ├── components/         # React 组件
│   │   └── lib/                # 工具库/类型定义
│   └── scripts/                # 启动脚本
└── workspace/                  # 生成的项目存储
```

---

## 🔌 API 概览

### REST API

| 模块 | 端点示例 | 说明 |
|------|----------|------|
| 认证 | `POST /api/auth/login` | 用户登录 |
| 项目 | `GET /api/projects` | 获取项目列表 |
| 文件 | `GET /api/projects/{id}/files` | 获取项目文件 |
| 模板 | `GET /api/templates` | 获取项目模板 |
| 分享 | `POST /api/projects/{id}/share` | 创建分享链接 |

### WebSocket

| 端点 | 消息类型 | 说明 |
|------|----------|------|
| `/ws/chat/{client_id}` | `create_project` | 创建新项目 |
| | `continue_conversation` | 多轮对话 |
| | `agent_message` | Agent 消息推送 |
| | `progress` | 进度更新 |

> 完整 API 文档请参阅 [mgx_clone/README.md](mgx_clone/README.md)

---

## 🏛️ 架构设计

```
┌─────────────┐     WebSocket      ┌─────────────┐     MetaGPT     ┌─────────────┐
│   前端      │ ◄────────────────► │   后端      │ ◄─────────────► │   LLM API   │
│  (Next.js)  │                    │  (FastAPI)  │                 │  (OpenAI)   │
└─────────────┘                    └─────────────┘                 └─────────────┘
      │                                   │
      │        REST API                   │
      │ ◄───────────────────────────────► │
      │                                   │
      │                            ┌──────┴──────┐
      │                            │   SQLite    │
      │                            │  Database   │
      └────────────────────────────┴─────────────┘
```

---

## ⚠️ 注意事项

1. **API 消耗**: 项目生成需要消耗 LLM API 调用，请确保有足够的额度
2. **生成时间**: 复杂项目可能需要 5-10 分钟生成
3. **工作目录**: 生成的代码存储在 `workspace/` 目录
4. **数据备份**: 建议定期备份 `mgx_clone/data/mgx_clone.db` 数据库

---

## 🗺️ 路线图

- [x] 多 Agent 协作生成代码
- [x] WebSocket 实时通信
- [x] Monaco Editor 代码编辑
- [x] 多轮对话支持
- [x] 用户认证系统
- [x] 项目分享功能
- [x] Agent 提问交互
- [ ] 多模型切换支持
- [ ] 自定义 Agent 配置
- [ ] Docker 一键部署
- [ ] PostgreSQL 生产数据库

---

## 🤝 贡献

欢迎贡献代码！请遵循以下步骤：

1. Fork 本仓库
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

> 📋 开发规范请参阅 [.cursor/rules/projectrule.mdc](.cursor/rules/projectrule.mdc)

---

## 📄 License

本项目基于 [MIT License](LICENSE) 开源。

---

## 🙏 致谢

- [MetaGPT](https://github.com/geekan/MetaGPT) - 强大的多 Agent 协作框架
- [MGX.dev](https://mgx.dev/) - 灵感来源

---

<p align="center">
  Made with ❤️ by the Community
</p>
