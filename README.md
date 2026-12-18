# 天天有保 AI 保险助手（Policy Assistant）

> **天天有保平台**内嵌 AI 保险助手核心编排服务：基于 **LangGraph** 构建多智能体协同工作流，覆盖**保险问答、核保辅助、产品推荐、保单查询与日常闲聊**场景，支持两级意图路由、多轮会话持久化、核保人机中断追问（HITL）、MCP 工具调用与 A2A 知识库协同。

---

## 核心特性

- **多智能体状态图编排（LangGraph）**：基于 `AdvisorState` 状态定义驱动主控编排与各领域能力节点，实现会话态隔离与可观测流转。
- **两级意图路由（规则 + 大模型）**：在 `agent/router.py` 中结合规则匹配与 LLM 分类，并携带上轮对话上下文解决指代消解与连续追问。
- **核保 HITL 中断追问与槽位回填**：在 `agent/underwrite/` 中构建槽位状态机（`slots.py` / `service.py` / `tool.py`），在缺失健康告知或关键信息时触发结构化追问并支持断点恢复（Resume）。
- **MCP & A2A 协议集成**：通过 `langchain-mcp-adapters` 对接核保/业务工具，通过 `a2a-sdk` 调用独立知识库服务 [`policy-knowledge`](https://github.com/3247017691/policy-knowledge)。
- **多轮状态持久化**：使用 `langgraph-checkpoint-postgres`（`agent/checkpoint.py`）落库会话检查点，结合 Redis 缓存与 Nacos 配置/服务发现。

---

## 系统架构

```mermaid
flowchart LR
    Client["C端 / Web 客户端"] --> API["FastAPI (web/WebApp.py)"]
    API --> Orch["编排入口 (agent/orchestrator.py)"]
    Orch --> Router["两级意图路由 (agent/router.py)"]
    Router --> Graph["LangGraph 状态图 (agent/graph.py)"]

    Graph --> Advisor["保险顾问 / RAG 问答"]
    Graph --> Underwrite["核保节点 (HITL 槽位 + MCP 工具)"]
    Graph --> Recommend["产品推荐工具 (agent/recommend)"]
    Graph --> Order["保单/业务工具 (agent/insurance)"]
    Graph --> Chitchat["通用闲聊"]

    Advisor -- "A2A 协议" --> PK["policy-knowledge 知识库服务"]
    Graph <--> PG["PostgreSQL Checkpoint"]
    Orch <--> Infra["Redis · Nacos · Milvus"]
```

---

## 目录结构

```text
policy-assistant/
├── main.py                    # 服务启动入口（Uvicorn + FastAPI）
├── application.yml            # 应用配置模板
├── environment.yml            # Conda / Python 3.13 依赖清单
├── agent/
│   ├── graph.py               # AdvisorState 与 LangGraph 状态图编排
│   ├── orchestrator.py        # 对话编排主流程
│   ├── router.py              # 规则 + LLM 两级意图路由
│   ├── advisor.py             # 顾问服务与上下文组装
│   ├── advisor_session.py     # 会话管理
│   ├── checkpoint.py          # PostgreSQL 检查点持久化
│   ├── prompts.py             # 各智能体系统提示词
│   ├── underwrite/            # 核保服务、HITL 槽位状态机与工具
│   ├── recommend/             # 保险产品推荐工具
│   └── insurance/             # 业务/保单查询工具
├── web/                       # FastAPI 路由与 SSE/HTTP 接口（WebApp.py, routers/）
├── core/                      # LLM 调用封装与核心基础设施
├── config/                    # 配置加载与日志管理
├── common/                    # 通用常量与响应定义
├── dao/ / pojo/ / sql/ / util/
```

---

## 技术栈

| 维度 | 选型 |
| :--- | :--- |
| 运行时与 Web 框架 | Python 3.13、FastAPI `0.143`、Uvicorn |
| 智能体编排与协议 | LangGraph `1.2`、LangChain `1.4`、`langchain-mcp-adapters`、`a2a-sdk` |
| 持久化与向量检索 | PostgreSQL (`psycopg` + `langgraph-checkpoint-postgres`)、SQLAlchemy、PyMilvus、Redis |
| 注册与配置中心 | Nacos (`nacos-sdk-python`) |

---

## 关联仓库（天天有保 AI 生态）

| 仓库 | 说明 |
| :--- | :--- |
| [**policy-knowledge**](https://github.com/3247017691/policy-knowledge) | 独立 RAG 知识库与 A2A Server（文档解析、混合检索、MySQL+RAG 双路问答） |
| [**retrieval-evaluation-lab**](https://github.com/3247017691/retrieval-evaluation-lab) | 离线 RAG 检索与 RAGAS 四维评测实验 |
| [**policyhub-cloud**](https://github.com/3247017691/policyhub-cloud) | 天天有保 Spring Cloud 12 模块保险业务后端（含 `policyhub-rule` 规则核保模块） |
| [**policyhub-mobile-web**](https://github.com/3247017691/policyhub-mobile-web) | 天天有保 C 端移动端前端（Vue 3 + TypeScript） |
| [**policyhub-admin-web**](https://github.com/3247017691/policyhub-admin-web) | 天天有保管理后台前端（Vue 3 + TypeScript） |

---

## 快速开始

```bash
# 1. 创建并激活 Conda 环境
conda env create -f environment.yml
conda activate insurance_env_3135

# 2. 配置本地环境变量与 application.yml（PostgreSQL、Redis、Nacos、Milvus、LLM Key 等）
# 注意：请勿将真实密钥或线上凭证提交至版本控制

# 3. 启动服务
python main.py
```
