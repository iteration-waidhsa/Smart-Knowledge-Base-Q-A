# 🤖 智能知识库问答系统

基于 **FastAPI + LangChain + RAG + Agent** 的智能问答系统，支持文档上传、知识库检索、Agent 工具调用。

## ✨ 功能特性

- 📚 **文档管理**：支持 PDF、TXT、Markdown、DOCX 格式文档上传
- 🔍 **RAG 检索**：基于向量相似度的智能检索（ChromaDB）
- 🤖 **Agent 对话**：支持工具调用的智能对话（知识库检索、时间查询、计算器）
- 💬 **多轮对话**：支持上下文理解
- 🎨 **可视化界面**：Streamlit 前端，友好易用
- 🐳 **Docker 部署**：一键部署

## 🛠️ 技术栈

| 层级 | 技术 |
|------|------|
| API 框架 | FastAPI |
| LLM | Anthropic Claude (3.5 Sonnet) |
| Agent | LangChain Agent |
| RAG | LangChain + ChromaDB |
| 前端 | Streamlit |
| 文档处理 | LangChain Document Loaders |

## 📁 项目结构

```
smart-kb-qa/
├── app/
│   ├── main.py              # FastAPI 入口
│   ├── config.py             # 配置管理
│   ├── api/
│   │   ├── chat.py           # 对话 API
│   │   ├── documents.py      # 文档管理 API
│   │   └── health.py         # 健康检查
│   ├── core/
│   │   ├── rag.py            # RAG 检索引擎
│   │   ├── agent.py          # Agent 工具调用
│   │   ├── embeddings.py     # 向量嵌入
│   │   └── llm.py            # LLM 封装
│   ├── models/
│   │   └── schemas.py        # Pydantic 模型
│   └── utils/
│       └── document_loader.py # 文档加载器
├── frontend/
│   └── app.py                # Streamlit 前端
├── tests/                    # 测试文件
├── docker-compose.yml        # Docker 部署
└── requirements.txt          # 依赖列表
```

## 🚀 快速开始

### 1. 克隆项目

```bash
git clone <your-repo-url>
cd smart-kb-qa
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，填入你的 Anthropic API Key
```

### 4. 启动后端

```bash
uvicorn app.main:app --reload --port 8000
```

访问 API 文档：http://localhost:8000/docs

### 5. 启动前端

```bash
streamlit run frontend/app.py
```

访问前端界面：http://localhost:8501

## 🐳 Docker 部署

```bash
# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填入你的 Anthropic API Key

# 启动服务
docker-compose up -d

# 访问
# API: http://localhost:8000
# 前端: http://localhost:8501
```

## 📖 API 接口

### 对话接口

```bash
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{"message": "什么是 RAG？", "use_agent": false}'
```

### 上传文档

```bash
curl -X POST "http://localhost:8000/api/documents/upload" \
  -F "file=@your_document.pdf"
```

### 获取文档列表

```bash
curl "http://localhost:8000/api/documents"
```

## 🧪 运行测试

```bash
pytest tests/ -v
```

## 💡 简历描述参考

> **智能知识库问答系统** | Python, FastAPI, LangChain, RAG, Agent
>
> - 设计并实现基于 RAG 的智能问答系统，支持 PDF/TXT/Markdown/DOCX 多格式文档上传
> - 使用 ChromaDB 向量数据库存储文档 embedding，实现高效语义检索
> - 集成 LangChain Agent，支持工具调用（知识库检索、计算器、时间查询）
> - 采用 FastAPI 构建 RESTful API，支持异步处理和自动文档生成
> - 使用 Streamlit 构建可视化前端，提供友好的交互体验
> - 编写单元测试，使用 Docker 容器化部署

## 📄 License

MIT License
