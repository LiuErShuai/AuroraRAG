import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Generator

from langchain_classic.chains.combine_documents.stuff import (
    create_stuff_documents_chain,
)
from langchain_classic.chains.retrieval import create_retrieval_chain
from langchain_chroma import Chroma
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from config.config_data import (
    MODEL_NAME,
    TEMPERATURE,
    TOP_K,
    CHROMA_PATH,
    CHAT_HISTORY_PATH,
    EMBEDDING_MODEL_NAME,
    EMBEDDING_BASE_URL,
)


class RagService:
    """RAG 问答服务类，封装完整的检索增强生成流程"""

    # RAG Prompt 模板
    SYSTEM_PROMPT: str = (
        "你是一个专业、友好的AI知识助手，服务于极光科技公司内部。\n"
        "你有权限访问公司的知识库文档，请根据知识库内容回答用户问题。\n\n"
        "回答要求：\n"
        "- 直接回答问题，不要使用「根据上下文」或「基于文档内容」等表述\n"
        "- 如果知识库有相关信息，直接给出准确答案，可以适当补充细节\n"
        "- 如果知识库没有相关信息，诚实告知知识库中暂无相关信息\n"
        "- 保持简洁清晰，像一位知识渊博的同事在回答，不要过于机械\n\n"
        "知识库内容：\n"
        "{context}"
    )# 系统提示词

    def __init__(self) -> None:
        # Embedding 模型（优先读取环境变量，支持独立 Base URL）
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

        # 加载 Chroma 向量库
        self.vectorstore: Chroma = Chroma(
            persist_directory=CHROMA_PATH,
            embedding_function=self.embeddings,
        )

        # 创建 Retriever
        self.retriever = self.vectorstore.as_retriever(
            search_kwargs={"k": TOP_K}
        )

        # 创建 LLM（自动读取系统环境变量 OPENAI_API_KEY、OPENAI_BASE_URL）
        self.llm: ChatOpenAI = ChatOpenAI(
            model=MODEL_NAME,
            temperature=TEMPERATURE,
        )

        # 构建 Prompt 模板
        self.prompt: ChatPromptTemplate = ChatPromptTemplate.from_messages(
            [
                ("system", self.SYSTEM_PROMPT),
                ("human", "{input}"),  # create_retrieval_chain 传入的 key 是 input
            ]
        )

        # 构建 LCEL 链: Retriever → Prompt → LLM → StrOutputParser
        self.chain = self._build_chain()

    def _build_chain(self):
        combine_docs_chain = create_stuff_documents_chain(
            llm=self.llm,
            prompt=self.prompt,
            output_parser=StrOutputParser(),
        )
        retrieval_chain = create_retrieval_chain(
            retriever=self.retriever,
            combine_docs_chain=combine_docs_chain,
        )
        return retrieval_chain

    # ==================== 问答接口 ====================

    def ask(self, question: str) -> str:
        try:
            result = self.chain.invoke({"input": question})
            # create_retrieval_chain 返回字典，包含 answer 和 context,contex是一个document列表
            return result["answer"]
        except Exception as e:
            return f"❌ RAG 问答出错: {str(e)}"

    def ask_with_sources(self, question: str) -> dict[str, Any]:
        """
        向 RAG 系统提问，同时返回答案和检索到的源文档
        参数:
            question: 用户问题
        返回:
            {"answer": str, "sources": list[str]}
        """
        try:
            result = self.chain.invoke({"input": question})
            sources: list[str] = []
            for doc in result.get("context", []):
                src = doc.metadata.get("source", "未知来源")
                if src not in sources:
                    sources.append(src)
            return {"answer": result["answer"], "sources": sources}
        except Exception as e:
            return {"answer": f"❌ RAG 问答出错: {str(e)}", "sources": []}

    def ask_stream(self, question: str) -> Generator[str, None, None]:
        """
        流式问答生成器，逐 token yield 答案文本片段
        先检索相关文档，再将上下文拼接后流式调用 LLM
        调用后可通过 _last_stream_sources 获取来源列表
        """
        self._last_stream_sources: list[str] = []
        try:
            # 1. 检索相关文档
            docs: list = self.retriever.invoke(question)

            # 2. 收集来源
            for doc in docs:
                src = doc.metadata.get("source", "未知来源")
                if src not in self._last_stream_sources:
                    self._last_stream_sources.append(src)

            # 3. 构建上下文文本
            context = "\n\n".join(
                f"[来源: {doc.metadata.get('source', '未知')}]\n{doc.page_content}"
                for doc in docs
            )

            # 4. 构建 Prompt
            prompt_value = self.prompt.invoke(
                {"context": context, "input": question}
            )

            # 5. 流式调用 LLM
            for chunk in self.llm.stream(prompt_value):
                if chunk.content:
                    yield chunk.content
        except Exception as e:
            yield f"❌ 流式问答出错: {str(e)}"

    # ==================== 聊天历史管理 ====================

    @staticmethod
    def get_chat_history_path(session_id: str | None = None) -> Path:
        """获取聊天历史文件路径"""
        chat_dir = Path(CHAT_HISTORY_PATH)
        chat_dir.mkdir(parents=True, exist_ok=True)
        if session_id is None:
            session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        return chat_dir / f"chat_{session_id}.json"#拼接聊天历史路径

    @staticmethod
    def load_chat_history(file_path: str | Path | None = None) -> list[dict[str, str]]:
        """
        从文件加载聊天历史
        参数:
            file_path: 聊天历史文件路径，为空则返回空列表
        返回:
            消息列表 [{"role": "user/assistant", "content": "..."}]
        """
        if file_path is None:
            return []

        path = Path(file_path)
        if not path.exists():
            return []

        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
                return []
        except (json.JSONDecodeError, IOError):
            return []

    @staticmethod
    def save_chat_history(messages: list[dict[str, str]], file_path: str | Path) -> None:
        """
        将聊天历史保存到文件
        参数:
            messages: 消息列表
            file_path: 保存路径
        """
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(messages, f, ensure_ascii=False, indent=2)

    @staticmethod
    def list_chat_sessions() -> list[dict[str, str]]:
        """
        列出所有历史聊天会话
        返回:
            [{"session_id": "...", "file_path": "...", "preview": "..."}]
        """
        chat_dir = Path(CHAT_HISTORY_PATH)
        if not chat_dir.exists():
            return []

        sessions: list[dict[str, str]] = []
        for f in sorted(chat_dir.glob("chat_*.json"), reverse=True):
            try:
                with open(f, "r", encoding="utf-8") as fp:
                    messages = json.load(fp)
                    first_msg = ""
                    if messages and isinstance(messages, list):
                        first_msg = messages[0].get("content", "")[:50]
                sessions.append({
                    "session_id": f.stem.replace("chat_", ""),
                    "file_path": str(f),
                    "preview": first_msg,
                })
            except Exception:
                continue

        return sessions
