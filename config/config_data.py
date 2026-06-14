"""
RAG 项目配置文件
统一管理所有参数，后续调参只需修改此文件
"""
# ==================== LLM 配置 ====================
# 模型名称（兼容 OpenAI 接口的模型均可）
MODEL_NAME: str = "deepseek-chat"

# 生成温度（0~1，越低越确定，越高越随机）
TEMPERATURE: float = 0.3

# ==================== Embedding 配置 ====================

# Embedding 模型名称
EMBEDDING_MODEL_NAME: str = "text-embedding-3-small"

# Embedding 服务 Base URL（若为空则使用系统环境变量 OPENAI_BASE_URL）
# DeepSeek 不提供 Embedding API，需单独配置此项
# 可选方案：1) 搭本地 Ollama  2) 用其他兼容 OpenAI Embedding 的服务
EMBEDDING_BASE_URL: str = ""
# ==================== 文档切块配置 ====================
# 每个文本块的最大字符数
CHUNK_SIZE: int = 500

# 相邻文本块之间的重叠字符数
CHUNK_OVERLAP: int = 100
# ==================== 检索配置 ====================
# 检索时返回的最相关文档块数量
TOP_K: int = 3
# ==================== 路径配置 ====================
# Chroma 向量数据库持久化目录
CHROMA_PATH: str = "chroma_db"
# 上传文件存储目录
DATA_PATH: str = "data"
# 聊天历史记录存储目录
CHAT_HISTORY_PATH: str = "chat_history"
# 文件入库历史记录文件（用于 MD5 去重）
FILE_HISTORY_PATH: str = "file_history.json"

# ==================== 项目依赖包 ====================
#
# [UI 框架]
# streamlit              — Web 界面框架
#
# [LangChain 核心]
# langchain              — LangChain 核心库
# langchain-core         — LangChain 基础抽象（Runnable、Document 等）
# langchain-openai       — OpenAI/ChatOpenAI/OpenAIEmbeddings 集成
#
# [LangChain 扩展]
# langchain-community    — 文档加载器（PyPDFLoader/TextLoader/CSVLoader 等）
# langchain-chroma       — Chroma 向量数据库集成
# langchain-classic      — 经典 Chain（create_stuff_documents_chain 等）
# langchain-text-splitters — 文本分割器（RecursiveCharacterTextSplitter）
#
# [向量数据库]
# chromadb               — Chroma 向量数据库引擎
#
# [文档处理]
# pypdf                  — PDF 文档解析
#
# [工具]
# tiktoken               — OpenAI Token 计数工具
