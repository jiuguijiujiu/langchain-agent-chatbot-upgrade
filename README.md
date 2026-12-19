# 扫地机器人智能客服 Agent

基于 LangChain v1 + LangGraph 构建的扫地/扫拖一体机器人智能客服项目。支持 RAG 知识库检索、工具调用（ReAct）、Middleware 动态提示词切换、SqliteSaver 会话持久化，并通过 FastAPI + SSE 提供流式问答服务，Streamlit 作为前端调用方。

## 功能特性

- **RAG 知识库**：基于 Chroma 向量库与 DashScope Embedding，支持 txt/pdf 文档增量导入、MD5 去重、元数据记录（来源、时间）。
- **Agent 工具调用**：内置知识库检索、天气/位置查询、用户 ID/当前月份获取、外部使用记录查询、报告场景标记等工具。
- **Middleware 中间件**：
  - 模型调用前日志记录；
  - 工具调用监控与异常兜底（工具失败时返回 `ToolMessage` 给模型，由模型决定重试或降级回答）；
  - 动态提示词：检测到报告生成场景时自动切换为报告专用提示词。
- **会话持久化**：基于 LangGraph `SqliteSaver`，按前端传入的 `thread_id` 隔离会话，服务重启后历史不丢失；前端提供“新对话”按钮。
- **真 Token 流式输出**：`ChatTongyi(streaming=True)` + `stream_mode="messages"`，FastAPI 通过 SSE 将 token 实时推送给前端。
- **服务化架构**：FastAPI 暴露 `/api/agent/chat`，Streamlit 仅作为调用方，前后端解耦。
- **容器化部署**：提供 Dockerfile 与 docker-compose 编排，API 与前端分容器运行，运行数据挂载到宿主机 `storage/`。

## 演示

- 在线演示：按需开启（面试或需要查看时联系作者获取访问地址）。
- 本地演示：按下方「快速开始」启动后访问 `http://localhost:8501`。

## 架构

```text
Streamlit (qa_app.py)
    │  HTTP POST + SSE
    ▼
FastAPI (main.py / router/agent.py / schema/agent.py)
    │
    ▼
LangGraph Agent (agent/agent_model.py, create_agent)
    ├── Middleware: before_model_logger / wrap_tool_call / dynamic_prompt
    ├── Tools: rag_summarize / 天气 / 位置 / 用户ID / 月份 / 外部记录 / 报告标记
    ├── RAG: RagService → KnowledgeBase → Chroma (storage/chroma_db)
    └── Checkpointer: SqliteSaver (storage/checkpoints.sqlite)
```

## 项目结构

```text
Agent_project/
├── main.py                     # FastAPI 入口
├── router/agent.py             # /api/agent/chat SSE 接口
├── schema/agent.py             # 请求模型 ChatRequest
├── qa_app.py                   # Streamlit 问答前端（调用 FastAPI）
├── upload_file_app.py          # Streamlit 知识库上传页（txt）
├── agent/
│   ├── agent_model.py          # Agent 创建、SqliteSaver、流式输出
│   ├── agent_tool.py           # 工具定义
│   └── agent_middleware.py     # 日志、工具监控、动态提示词中间件
├── rag/
│   ├── knowledge_base.py       # 文档加载、切分、MD5 去重、Chroma 入库/检索
│   └── rag_service.py          # RAG 检索与生成链
├── config/                     # YAML 配置
│   ├── model.yml               # 对话/Embedding 模型
│   ├── chroma.yml              # 向量库与切分参数
│   ├── agent.yml               # 外部数据路径
│   ├── prompts.yml             # 提示词文件路径
│   └── app.yml                 # 上传页文件类型
├── prompts/                    # 系统提示词与 RAG 提示词
├── data/                       # 知识库种子文档与外部记录 CSV
├── utils/                      # 配置、日志、模型工厂、加载器等
├── storage/                    # 运行时数据（git 忽略）
│   ├── chroma_db/              # Chroma 持久化目录
│   ├── md5.txt                 # 已入库文件/文本 MD5
│   ├── checkpoints.sqlite      # 会话状态
│   └── logs/                   # 日志
├── Dockerfile                  # API 镜像构建
├── docker-compose.yml          # api + ui 服务编排
├── .dockerignore
├── requirements.txt
└── README.md
```

## 快速开始

### 方式一：本地运行

#### 1. 环境准备

- Python 3.10+
- 设置 DashScope API Key 环境变量：

```powershell
$env:DASHSCOPE_API_KEY = "你的 API Key"
```

#### 2. 安装依赖

```powershell
pip install -r requirements.txt
```

#### 3. 初始化知识库（首次或数据变更后）

```powershell
python -m rag.knowledge_base
```

该命令会扫描 `data/` 下的 txt/pdf 文档，切分后写入 `storage/chroma_db`，并将文件 MD5 记录到 `storage/md5.txt`。

#### 4. 启动后端

```powershell
uvicorn main:app --host 0.0.0.0 --port 8000
```

接口文档：`http://127.0.0.1:8000/docs`

#### 5. 启动前端

```powershell
streamlit run qa_app.py
```

默认调用 `http://127.0.0.1:8000/api/agent/chat`，可通过环境变量覆盖：

```powershell
$env:API_URL = "http://127.0.0.1:8000/api/agent/chat"
```

知识库上传页（可选）：

```powershell
streamlit run upload_file_app.py
```

### 方式二：Docker Compose 启动

需要本机安装 Docker Desktop 并确保 Docker 引擎已启动。

1. 在项目根目录创建 `.env`（已在 `.gitignore` 中，不会提交）：

```env
DASHSCOPE_API_KEY=你的 API Key
```

2. 构建并启动 `api` 与 `ui` 两个服务：

```powershell
docker compose up -d --build
```

3. 首次启动且 `storage/` 为空时，初始化知识库：

```powershell
docker compose run --rm api python -m rag.knowledge_base
```

4. 访问：

- 前端：`http://localhost:8501`
- API 文档：`http://localhost:8000/docs`

常用命令：

```powershell
docker compose ps              # 查看服务状态
docker compose logs -f         # 查看日志
docker compose down            # 停止并移除容器
docker compose up -d --build   # 代码变更后重新构建启动
```

说明：`api` 容器挂载 `./storage:/app/storage`，Chroma、会话 sqlite、日志等运行数据保存在宿主机；`ui` 容器通过 Docker 内部网络 `http://api:8000` 调用后端，不直接访问向量库。

## API 说明

### `POST /api/agent/chat`

请求体：

```json
{
  "message": "机器人充不进电怎么办？",
  "session_id": "用户会话 ID"
}
```

响应为 `text/event-stream`：

```text
data: {"content": "..."}

data: {"content": "..."}

data: [DONE]
```

出错时返回错误事件：

```text
data: {"error": "错误信息"}
```

`session_id` 会作为 LangGraph 的 `thread_id`，同一 `session_id` 共享会话历史。

## 配置说明

- `config/model.yml`：`chat_model_name`（默认 `qwen3.7-max`）、`embedding_model_name`（默认 `text-embedding-v4`）。
- `config/chroma.yml`：向量库路径、检索 `k`、`chunk_size` / `chunk_overlap` / `separators`、允许导入的文件类型。
- `config/agent.yml`：外部使用记录 CSV 路径。
- `config/prompts.yml`：主提示词、RAG 提示词、报告提示词路径。
- `config/app.yml`：上传页允许的文件类型。

## 设计取舍与已知限制

- **同步路由 + 线程池**：FastAPI 路由与生成器均为同步实现，由 Starlette 在线程池中迭代，避免阻塞事件循环；当前单 worker 运行，未做全面异步化。
- **会话存储**：使用 `SqliteSaver` 单文件持久化，适合单机/个人部署；多 worker 或多实例部署需改为 MySQL/Postgres CheckpointSaver 或异步版本。
- **Chroma 单写入进程**：API 服务与 `upload_file_app.py` 都会直接访问 `storage/chroma_db`，演示时避免同时写入；后续可将知识库上传收敛到 FastAPI 接口。
- **工具数据为模拟数据**：天气、位置、用户 ID、月份等为 mock，外部使用记录来自 `data/external/records.csv`。
- **RAG 参数**：当前 `chunk_size=200`、`chunk_overlap=20`，后续可结合评测集调优。
- **未实现长期记忆**：当前仅保存会话历史；跨会话用户画像可后续通过 middleware + 用户记忆存储扩展。

## 后续可优化方向

- 将知识库上传、会话列表/删除等功能统一到 FastAPI 服务；
- 增加 RAG 检索评测与自动化测试；
- 接入真实用户系统与长期记忆。
