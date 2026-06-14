<h1 align="center">
  <img src="https://img.shields.io/badge/AI-RAG-1a73e8?style=for-the-badge" alt="RAG">
  <img src="https://img.shields.io/badge/LangChain-1.x-34D399?style=for-the-badge" alt="LangChain">
  <img src="https://img.shields.io/badge/Python-3.11+-F59E0B?style=for-the-badge" alt="Python">
  <br>
  ⚡ 极光 AI 知识库
</h1>

<p align="center">
  <b>基于 LangChain + Streamlit + ChromaDB 的企业级 RAG 检索增强生成问答平台</b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/状态-生产可用-success?style=flat-square">
  <img src="https://img.shields.io/badge/文档-100+篇-blue?style=flat-square">
  <img src="https://img.shields.io/badge/Chat模型-DeepSeek-6366f1?style=flat-square">
  <img src="https://img.shields.io/badge/Embedding-硅基流动-0d9488?style=flat-square">
  <img src="https://img.shields.io/badge/许可-MIT-green?style=flat-square">
</p>

---

## 🎯 项目定位

一个**生产级**的本地 RAG 知识库问答系统。上传 PDF、TXT、CSV、JSON 等企业内部文档，自动构建向量知识库，通过自然语言与文档「对话」——让 AI 基于你的私有数据给出精准回答，而非凭空编造。

> 💬 _"试用期是多久？" → 「根据员工手册，试用期为三个月，表现优秀者可申请提前转正。」_  
> 💬 _"API 超时的错误码？" → 「错误码 20002，对应查询超时(>120s)，建议优化查询或缩小数据范围。」_

---

## 🧩 核心功能

### 📤 知识库管理 — `app_file_uploader.py`

| 功能 | 图标 | 说明 |
|------|:---:|------|
| **多格式加载** | 📄 | 自动识别 PDF / TXT / CSV / JSON，选择合适的 Loader |
| **MD5 去重** | 🔒 | 计算文件 MD5，已入库的同内容文件自动跳过 |
| **智能切块** | ✂️ | RecursiveCharacterTextSplitter：`chunk_size=500`，`chunk_overlap=100` |
| **向量化入库** | 🧮 | OpenAIEmbeddings 向量化 → ChromaDB 持久化，支持增量追加 |
| **批量上传** | 📦 | 多文件同时上传 + 进度条跟踪 + 自动计时 |
| **清空选择** | 🗑 | 一键清空已选文件（不提交） |
| **结果持久化** | 💾 | 入库结果存入 `session_state`，页面刷新不丢失 |
| **状态看板** | 📊 | 实时显示文档块总数、已入库文件数、向量引擎类型 |

### 🤖 智能问答 — `app_qa.py`

| 功能 | 图标 | 说明 |
|------|:---:|------|
| **现代 Chat UI** | 💬 | 参考 DeepSeek / ChatGPT 风格设计 |
| **精准检索** | 🔍 | Top-K=3 向量相似度检索，召回最相关文档块 |
| **自然回答** | 🧠 | LLM 基于上下文生成答案，直接、准确、像同事聊天 |
| **来源追溯** | 📖 | 每条回答标注参考文档，小字展示不干扰阅读 |
| **建议问题** | 💡 | 根据知识库文件名自动生成推荐问题，刷新即换 |
| **多会话** | 💬 | 新建 / 切换 / 删除对话，左侧栏管理历史会话 |
| **聊天持久化** | 📝 | 自动保存到 `chat_history/`，重启不丢失 |
| **自适应气泡** | 🫧 | 用户消息气泡宽度自适应内容，短问紧凑，长问换行 |

### ⚙️ 架构设计

| 特性 | 图标 | 说明 |
|------|:---:|------|
| **多模型协同** | 🔀 | Chat (DeepSeek) ↔ Embedding (硅基流动) 各走各的 API，互不干扰 |
| **LCEL 管道** | ⛓️ | 纯 `\|` 声明式链：`Retriever → Format → Prompt → LLM → Output` |
| **配置分离** | ⚙️ | 所有参数在 `config/config_data.py`，环境变量优先 |
| **异常处理** | 🛡️ | 全链路 try/except + 友好错误提示 |
| **类型安全** | 🏷️ | 完整 Python 类型注解 + 中文注释 |

---

## 🛠️ 技术栈

### 前端

| 技术 | 版本 | 角色 |
|------|------|------|
| [Streamlit](https://streamlit.io) | 1.58 | Web UI 框架，Chat 组件 |
| CSS3 | — | 自定义样式（气泡/卡片/动效） |

### LangChain 生态

| 包 | 版本 | 职责 |
|------|------|------|
| `langchain` | 1.3.7 | 核心框架 |
| `langchain-core` | 1.4.6 | 基础抽象 (Runnable / Document / Prompt) |
| `langchain-openai` | 1.3.0 | ChatOpenAI / OpenAIEmbeddings |
| `langchain-community` | 0.4.2 | PDF / TXT / CSV 文档加载器 |
| `langchain-chroma` | 1.1.0 | ChromaDB 向量库集成 |
| `langchain-classic` | 1.0.8 | 经典 Chain（为兼容性保留） |
| `langchain-text-splitters` | 1.1.2 | RecursiveCharacterTextSplitter |

### 数据 & AI

| 技术 | 版本 | 职责 |
|------|------|------|
| [ChromaDB](https://www.trychroma.com) | 1.5.9 | 开源向量数据库，持久化存储 |
| [pypdf](https://pypi.org/project/pypdf/) | 6.13 | PDF 文档解析 |
| [tiktoken](https://github.com/openai/tiktoken) | 0.13 | OpenAI Token 计数 |
| DeepSeek-Chat | API | 对话 LLM（`deepseek-chat`） |
| SiliconFlow | API | Embedding 服务（`BAAI/bge-large-zh-v1.5`） |

---

## 📁 项目结构

```
rag_project/
│
├── 📄 README.md                ← 你正在看的文件
│
├── 🚀 app_file_uploader.py     # 知识库管理 Streamlit 页面
├── 💬 app_qa.py                # RAG 问答 Chat 页面
│
├── ⚙️ config/
│   └── config_data.py          # 全局配置（模型/切块/检索/路径/依赖）
│
├── 🧠 rag/
│   ├── knowledge_base.py       # KnowledgeBase 类（加载/去重/切块/向量化）
│   └── rag_service.py          # RagService 类（检索/Prompt/LLM/LCEL链/会话）
│
├── 📂 data/                    # 上传文件副本（按原名保存）
├── 🗄️ chroma_db/               # ChromaDB 持久化向量数据
├── 💾 chat_history/            # 聊天历史 JSON（chat_{session_id}.json）
├── 📝 file_history.json        # MD5 文件去重记录
│
└── 🧪 test_docs/               # 100 个测试文档
    ├── TXT (46)                # 企业制度/产品/技术/战略...
    ├── CSV (27)                # 员工/销售/运维/市场...
    └── JSON (27)               # 配置/对标/评估/调查...
```

---

## 🚀 快速开始

### 第一步：安装依赖

```bash
pip install streamlit langchain langchain-core langchain-openai \
    langchain-community langchain-chroma langchain-classic \
    langchain-text-splitters chromadb pypdf tiktoken
```

> ✅ 项目已有虚拟环境 `.venv/`，可直接使用。

### 第二步：配置环境变量

在 **Windows 系统环境变量** 中添加：

| 变量名 | 值示例 | 用途 |
|--------|--------|------|
| `OPENAI_API_KEY` | `sk-xxxxxxxx` | DeepSeek API Key（Chat 对话） |
| `OPENAI_BASE_URL` | `https://api.deepseek.com` | DeepSeek Chat 端点 |
| `EMBEDDING_API_KEY` | `sk-xxxxxxxx` | 硅基流动 API Key（Embedding） |
| `EMBEDDING_BASE_URL` | `https://api.siliconflow.cn/v1` | 硅基流动 Embedding 端点 |
| `EMBEDDING_MODEL_NAME` | `BAAI/bge-large-zh-v1.5` | Embedding 模型名称 |

> 💡 这是生产环境推荐配置。如想用本地 Ollama，把 `EMBEDDING_BASE_URL` 改为 `http://localhost:11434/v1` 即可。

### 第三步：启动应用

```bash
# 知识库管理（上传文档、构建向量库）
streamlit run app_file_uploader.py

# RAG 问答（基于知识库的智能对话）
streamlit run app_qa.py
```

### 第四步：开始使用

1. 打开 `app_file_uploader.py` → 选择 `test_docs/` 中的文档 → 点击「🚀 开始入库」
2. 打开 `app_qa.py` → 在聊天框输入问题（如"试用期多久？"）→ 获得 AI 回答
3. 点击推荐问题可快速体验

---

## 🔄 数据流

```
用户上传 (PDF/TXT/CSV/JSON)
   │
   ▼
MD5 去重检查 ──→ 重复文件 ──→ 🚫 跳过
   │
   ▼ (新文件)
data/ (保存副本)
   │
   ▼
PyPDFLoader / TextLoader / CSVLoader / JSON 加载
   │
   ▼
RecursiveCharacterTextSplitter (chunk_size=500, overlap=100)
   │
   ▼
OpenAIEmbeddings (硅基流动 BAAI/bge-large-zh-v1.5)
   │
   ▼
ChromaDB (chroma_db/)  ← 持久化向量库
   │
   ▼
file_history.json (记录 MD5)

═══════════════════════════════════════

用户提问 "试用期多久？"
   │
   ▼
Retriever (Top-K=3) → 检索最相关文档块
   │
   ▼
Format Docs → 拼接上下文
   │
   ▼
Prompt (系统提示 + 知识库内容 + 用户问题)
   │
   ▼
ChatOpenAI (DeepSeek deepseek-chat)
   │
   ▼
自然语言回答 + 📖 参考来源
```

---

## 🎯 应用场景

| 场景 | 价值 |
|------|------|
| 🏢 **企业知识库** | 上传制度/手册/FAQ，员工自然语言自助查询 |
| 📞 **智能客服** | 客服面对客户提问时，AI 秒级检索知识库给出标准答案 |
| 🎓 **新人培训** | 海量培训材料 → 对话式学习，随时提问 |
| 📊 **数据分析** | 上传业务数据 CSV/JSON，用中文直接问趋势和洞察 |
| 🔒 **合规审计** | 上传法规/政策文档，快速检索合规要求 |

---

## 🧪 测试文档

`test_docs/` 包含 **100 篇**覆盖企业全维度的测试文档：

| 领域 | 数量 | 示例 |
|------|:---:|------|
| 🧑‍💼 人力资源 | 12 | 入职必读 / 绩效考核 / 考勤管理 / 离职制度 / 培训计划... |
| 💰 财务法务 | 10 | 财务管理 / 合同审批 / 知识产权 / 融资历程 / 反商业贿赂... |
| 🖥️ 产品技术 | 18 | 产品全景 / 技术白皮书 / 系统架构 / API 文档 / 数据库规范... |
| 📈 销售市场 | 12 | 销售漏斗 / 渠道管理 / 数字营销 / 招投标 / 定价策略... |
| 🤝 客户成功 | 14 | CSM 手册 / 实施部署 / 客户案例 / 健康度模型 / Onboarding... |
| 🔧 研发运维 | 14 | 代码审查 / 测试管理 / DevOps / CI/CD / 值班制度... |
| 📊 数据 AI | 12 | 数据分析师图谱 / AI 大模型实践 / RAG 指南 / 数据治理... |
| 🎯 战略规划 | 8 | 年度战略 / 融资 IPO / 企业文化 / 竞品分析 / 数字化转型... |

---

## ⚠️ 注意事项

| 事项 | 说明 |
|------|------|
| 🔒 **ChromaDB 文件锁** | 清空向量库前必须 `Ctrl+C` 停止 Streamlit，否则 `.bin` 文件被占用 |
| 🧮 **Embedding 单独配置** | DeepSeek 不提供 Embedding API，必须单独配硅基流动或其他服务 |
| 🔄 **模型切换** | 修改 `config/config_data.py` → `MODEL_NAME` 即可换 Chat 模型 |
| ✂️ **切块参数变更** | 修改 `CHUNK_SIZE` 需清空 `chroma_db/` 重新入库 |
| 📝 **MD5 记录** | `file_history.json` 丢失后，同名文件再次上传不会触发去重提示 |

---

## 📊 系统规模

| 指标 | 数值 |
|------|------|
| 测试文档数 | 100 篇 |
| 入库文档块 | ~800+ chunks |
| 支持格式 | PDF / TXT / CSV / JSON |
| Embedding 维度 | 1024 (BAAI/bge-large-zh-v1.5) |
| Chat 模型 | deepseek-chat (DeepSeek) |
| 检索 Top-K | 3 |
| Chunk Size | 500 |
| Chunk Overlap | 100 |

---

## 🗺️ 路线图

- [x] 基础 RAG 管道（文档加载 → 切块 → 向量化 → 检索 → 生成）
- [x] MD5 文件去重
- [x] 多格式文档支持 (PDF/TXT/CSV/JSON)
- [x] 多模型协同 (DeepSeek Chat + SiliconFlow Embedding)
- [x] 纯 LCEL 管道链
- [x] ChatGPT 风格 Chat UI
- [x] 多会话管理
- [x] 动态建议问题
- [ ] Rerank 重排序（提升检索精度）
- [ ] 混合检索 (BM25 + 向量)
- [ ] 多轮对话上下文记忆
- [ ] 流式输出 (Streaming)
- [ ] RAGAS 自动化评估

---

<p align="center">
  <sub>Built with ❤️ for learning AI Agent & RAG technology</sub>
</p>
