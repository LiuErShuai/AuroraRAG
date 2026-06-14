"""
知识库构建模块
负责文档加载、MD5去重、文本切块、向量化、Chroma存储
"""

import hashlib
import json
import os
from pathlib import Path
from typing import Any

from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
    CSVLoader,
)
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config.config_data import (
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    CHROMA_PATH,
    DATA_PATH,
    FILE_HISTORY_PATH,
    EMBEDDING_MODEL_NAME,
    EMBEDDING_BASE_URL,
)


class KnowledgeBase:
    """知识库管理类，负责文档的加载、去重、切块与向量化存储"""

    def __init__(self) -> None:
        """初始化知识库：加载文件历史记录、Embedding模型、文本分割器"""
        self.file_history: dict[str, dict[str, str]] = self._load_file_history()# 加载文件历史

        # Embedding 模型（优先读取环境变量，支持独立 Base URL）
        # DeepSeek 不提供 Embedding API，需单独为 Embedding 配置服务地址
        embedding_model = os.environ.get("EMBEDDING_MODEL_NAME", EMBEDDING_MODEL_NAME)
        embedding_base_url = os.environ.get("EMBEDDING_BASE_URL", EMBEDDING_BASE_URL)
        embedding_api_key = os.environ.get("EMBEDDING_API_KEY", "")
        embeddings_kwargs: dict[str, str | bool] = {
            "model": embedding_model,
            "check_embedding_ctx_length": False,  # 禁用 token 化，直接发送原始文本
        }
        if embedding_base_url:
            embeddings_kwargs["openai_api_base"] = embedding_base_url
        if embedding_api_key:
            embeddings_kwargs["openai_api_key"] = embedding_api_key
        self.embeddings: OpenAIEmbeddings = OpenAIEmbeddings(**embeddings_kwargs)

        self.text_splitter: RecursiveCharacterTextSplitter = (
            RecursiveCharacterTextSplitter(
                chunk_size=CHUNK_SIZE,
                chunk_overlap=CHUNK_OVERLAP,
            )
        )# 文本分割器初始化
        # 懒加载向量库
        self._vectorstore: Chroma | None = None

    # ==================== 文件历史管理 ====================

    def _load_file_history(self) -> dict[str, dict[str, str]]:# 加载历史,json.load把file_history中的json文件转化为python对象
        """从 JSON 文件加载文件入库历史记录"""
        path = Path(FILE_HISTORY_PATH)
        if not path.exists():
            return {}
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
                return {}
        except (json.JSONDecodeError, IOError):
            return {}

    def _save_file_history(self) -> None:# 保存历史,json.dump把python对象保存为json文件
        """将文件入库历史记录保存到 JSON 文件"""
        path = Path(FILE_HISTORY_PATH)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.file_history, f, ensure_ascii=False, indent=2)

    # ==================== MD5 计算与去重 ====================

    @staticmethod
    def _compute_md5(file_path: str | Path) -> str:# 参数可以是字符串或者文件路径
        """计算文件的 MD5 哈希值"""
        hash_md5 = hashlib.md5()#创建哈希计算器对象
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()#返回文件的MD5哈希值,是一个32位16进制数

    def _is_duplicate(self, file_name: str, file_md5: str) -> bool:
        """检查文件是否已经入库（基于 MD5 判断）"""
        if file_name in self.file_history:
            return self.file_history[file_name].get("md5") == file_md5
        return False

    # ==================== 文档加载 ====================

    def _load_document(self, file_path: str | Path) -> list[Document]:
        """根据文件扩展名自动选择合适的文档加载器"""
        file_path = Path(file_path)
        suffix = file_path.suffix.lower()

        if suffix == ".pdf":
            loader = PyPDFLoader(str(file_path))
        elif suffix == ".txt":
            loader = TextLoader(str(file_path), encoding="utf-8")
        elif suffix == ".csv":
            loader = CSVLoader(str(file_path), encoding="utf-8")
        elif suffix == ".json":
            return self._load_json_document(file_path)
        else:
            raise ValueError(f"不支持的文件格式: {suffix}")

        return loader.load()

    @staticmethod
    def _load_json_document(file_path: Path) -> list[Document]:
        """加载 JSON 文件为 Document 对象"""
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)# json.load 将json文件转变为python对象

        # 将 JSON 内容格式化为可读文本
        text = json.dumps(data, ensure_ascii=False, indent=2)#将读取到的python对象重新格式化为美观的json字符串
        # 同时解析 JSON 中的字段作为元数据
        metadata: dict[str, Any] = {"source": str(file_path)}
        if isinstance(data, dict):
            for key in data:
                if isinstance(data[key], (str, int, float, bool)):
                    metadata[key] = data[key]

        return [Document(page_content=text, metadata=metadata)]

    # ==================== 文档切块 ====================

    def _split_documents(self, docs: list[Document]) -> list[Document]:
        """使用 RecursiveCharacterTextSplitter 对文档进行切块"""
        return self.text_splitter.split_documents(docs)

    # ==================== 向量库管理 ====================

    def _get_or_create_vectorstore(self) -> Chroma:
        """获取或创建 Chroma 向量库（懒加载，单例模式）"""
        if self._vectorstore is None:
            # Chroma 自动处理：目录存在则加载，不存在则新建
            Path(CHROMA_PATH).mkdir(parents=True, exist_ok=True)
            self._vectorstore = Chroma(
                persist_directory=CHROMA_PATH,
                embedding_function=self.embeddings,
            )
        return self._vectorstore

    # ==================== 公共接口 ====================

    def add_file(self, file_name: str, file_content: bytes) -> tuple[bool, str]:
        """
        添加文件到知识库
        参数:
            file_name: 原始文件名
            file_content: 文件的二进制内容
        返回:
            (是否成功, 提示信息)
        """
        try:
            # 1. 确保 data 目录存在
            data_dir = Path(DATA_PATH)
            data_dir.mkdir(parents=True, exist_ok=True)

            # 2. 保存文件到 data/ 目录
            save_path = data_dir / file_name
            with open(save_path, "wb") as f:
                f.write(file_content)#将传入的文件的二进制内容写入文件

            # 3. 计算 MD5 并去重检查
            file_md5 = self._compute_md5(save_path)
            if self._is_duplicate(file_name, file_md5):
                # 删除重复文件
                save_path.unlink()
                return False, f"❌ 文件「{file_name}」已经入库，跳过处理"

            # 4. 加载文档
            docs = self._load_document(save_path)
            if not docs:
                save_path.unlink()
                return False, f"❌ 文件「{file_name}」内容为空，无法处理"

            # 5. 文本切块
            chunks = self._split_documents(docs)
            if not chunks:
                save_path.unlink()
                return False, f"❌ 文件「{file_name}」切块后无有效内容"

            # 6. 添加到向量库
            vectorstore = self._get_or_create_vectorstore()
            vectorstore.add_documents(chunks)

            # 7. 记录入库历史
            self.file_history[file_name] = {"md5": file_md5}
            self._save_file_history()

            return True, f"✅ 文件「{file_name}」成功入库，共 {len(chunks)} 个文档块"

        except Exception as e:
            # 清理可能已保存的文件
            save_path = Path(DATA_PATH) / file_name
            if save_path.exists():
                save_path.unlink()
            return False, f"❌ 处理文件「{file_name}」时出错: {str(e)}"

    def get_document_count(self) -> int:
        """获取向量库中的文档块总数"""
        try:
            vectorstore = self._get_or_create_vectorstore()
            collection = vectorstore._collection
            return collection.count()
        except Exception:
            return 0

    def get_file_list(self) -> list[str]:
        """获取已入库的文件名列表"""
        return list(self.file_history.keys())
