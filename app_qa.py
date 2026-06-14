"""
RAG 知识库问答界面
参考 DeepSeek / ChatGPT 风格的 Streamlit Chat UI

streamlit run app_qa.py

"""

import os
import sys
from datetime import datetime
from pathlib import Path

import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rag.knowledge_base import KnowledgeBase
from rag.rag_service import RagService

# ==================== 页面配置 ====================
st.set_page_config(
    page_title="极光AI知识库",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==================== 全局 CSS ====================
st.markdown(
    """
<style>
    /* 隐藏默认 Streamlit 元素 */
    #MainMenu { visibility: hidden; }
    header { visibility: hidden; }
    footer { visibility: hidden; }

    /* 侧边栏样式 */
    [data-testid="stSidebar"] {
        background: #f8f9fb;
        border-right: 1px solid #e5e7eb;
    }
    [data-testid="stSidebar"] .stButton button {
        border-radius: 10px;
        font-weight: 500;
        transition: all 0.15s;
    }
    [data-testid="stSidebar"] .stButton button:hover {
        background: #e8ecf1;
    }

    /* 聊天消息容器 */
    .chat-container {
        max-width: 800px;
        margin: 0 auto;
        padding: 0 24px;
    }

    /* 用户消息气泡 */
    .user-bubble {
        display: inline-block;
        width: fit-content;
        background: #f0f4ff;
        border: 1px solid #d4e0ff;
        border-radius: 18px 18px 4px 18px;
        padding: 10px 18px;
        margin: 6px 0 6px auto;
        max-width: 85%;
        color: #1e293b;
        font-size: 0.95rem;
        line-height: 1.6;
    }

    /* AI 消息 */
    .ai-message {
        padding: 8px 0;
        color: #1e293b;
        font-size: 0.95rem;
        line-height: 1.75;
    }

    /* AI 消息中的引用区块 */
    .source-tag {
        display: inline-block;
        background: #f1f5f9;
        color: #64748b;
        padding: 3px 10px;
        border-radius: 6px;
        font-size: 0.78rem;
        margin: 2px 4px;
        border: 1px solid #e2e8f0;
    }

    /* 欢迎区域 */
    .welcome-box {
        text-align: center;
        padding: 60px 20px 40px 20px;
    }
    .welcome-box h2 {
        font-size: 1.6rem;
        font-weight: 700;
        color: #1e293b;
        margin-bottom: 8px;
    }
    .welcome-box p {
        color: #94a3b8;
        font-size: 0.95rem;
        margin-bottom: 28px;
    }

    /* 建议问题卡片 */
    .suggestion-row {
        display: flex;
        gap: 10px;
        justify-content: center;
        flex-wrap: wrap;
        margin: 0 auto 20px auto;
        max-width: 650px;
    }
    .suggestion-chip {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 20px;
        padding: 10px 18px;
        cursor: pointer;
        font-size: 0.88rem;
        color: #475569;
        transition: all 0.15s;
        white-space: nowrap;
    }
    .suggestion-chip:hover {
        border-color: #818cf8;
        color: #4f46e5;
        background: #f5f3ff;
    }

    /* 底部状态栏 */
    .status-bar {
        text-align: center;
        padding: 12px;
        color: #c0c8d4;
        font-size: 0.78rem;
        border-top: 1px solid #f1f5f9;
        margin-top: 20px;
    }

    /* 输入框区域 */
    .input-wrapper {
        max-width: 800px;
        margin: 0 auto;
        padding: 0 24px;
    }

    /* 隐藏 streamlit 聊天输入框默认圆角，用我们的自定义样式 */
    [data-testid="stChatInput"] textarea {
        border-radius: 14px !important;
        border: 1px solid #e2e8f0 !important;
        padding: 12px 16px !important;
    }
    [data-testid="stChatInput"] textarea:focus {
        border-color: #818cf8 !important;
        box-shadow: 0 0 0 3px rgba(129, 140, 248, 0.1) !important;
    }
</style>
""",
    unsafe_allow_html=True,
)

# ==================== 工具函数 ====================

def _new_session_id() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def _session_title(messages: list[dict]) -> str:
    """从第一条用户消息生成会话标题"""
    for m in messages:
        if m["role"] == "user":
            content = m["content"].strip()
            return content[:24] + ("…" if len(content) > 24 else "")
    return "新对话"


def _generate_suggestions(file_names: list[str]) -> list[str]:
    """根据知识库文件名自动生成建议问题"""
    import random

    # 文件名关键词 → 问题模板映射（匹配当前知识库100个文档）
    templates: dict[str, list[str]] = {
        "入职必读": ["入职第一天要做什么？", "公司有哪些常用系统？", "加班怎么算？请假流程是什么？"],
        "产品功能": ["极光AI平台有哪些核心功能？", "NL查询能做什么？支持哪些数据源？"],
        "数据驱动": ["数据驱动决策有哪些案例？", "零售行业用了极光后库存周转提升了多少？"],
        "数据分析师": ["数据分析师需要什么技能？", "从初级到专家怎么成长？"],
        "企业文化": ["极光科技的核心价值观是什么？", "极光有什么样的企业文化故事？"],
        "定价": ["SaaS专业版多少钱一个月？", "私有化部署怎么收费？", "有哪些折扣策略？"],
        "客户成功": ["CSM的职责是什么？", "客户健康度怎么评分？", "NDR是什么意思？"],
        "安全": ["数据安全有哪些保护措施？", "安全合规检查清单包含哪些内容？", "数据安全事件怎么分级？"],
        "Agent": ["AI Agent是什么？", "极光的AI Agent什么时候发布？"],
        "融资": ["极光融了几轮资？", "IPO计划是什么时候？"],
        "离职": ["离职流程是什么？", "竞业限制有哪些规定？", "知识交接包含哪些内容？"],
        "绩效考核": ["绩效考核分几个等级？", "绩效奖金的系数是多少？", "PIP是什么？"],
        "考勤": ["工作时间是怎么安排的？", "加班费怎么计算？", "远程办公有什么政策？"],
        "会议管理": ["会议有什么原则？", "常设会议有哪些？", "怎么预约会议室？"],
        "培训": ["新员工培训包含什么？", "有哪些培训课程？", "学习基金怎么使用？"],
        "项目管理": ["项目怎么分级？", "项目立项要走什么流程？"],
        "代码审查": ["Code Review关注什么？", "Review SLA是什么？"],
        "软件测试": ["测试策略是什么？", "缺陷怎么分级？", "P0缺陷修复要多久？"],
        "数据库": ["数据库备份策略是什么？", "大表DDL怎么执行？", "怎么连接生产数据库？"],
        "运维": ["值班制度是什么？", "告警怎么升级？", "变更窗口是什么时候？"],
        "售前": ["售前的流程是什么？", "怎么做Demo演示？", "怎么应对竞品比较？"],
        "敏捷": ["Scrum包含哪些仪式？", "Sprint多长？", "Story Points怎么估算？"],
        "灰度发布": ["灰度发布分几个阶段？", "什么情况会自动回滚？"],
        "实习生": ["实习周期多长？", "转正率目标是多少？"],
        "福利": ["公司有哪些特色福利？", "商保包含什么？", "公积金比例是多少？"],
        "组织架构": ["公司有哪些部门？", "研发团队多少人？", "公司有几个分公司？"],
        "竞品": ["极光的主要竞品有哪些？", "相比Tableau有什么优势？", "相比帆软有什么优势？"],
        "系统架构": ["技术架构分几层？", "用了哪些数据库？", "安全认证有哪些？"],
        "行业": ["有哪些行业解决方案？", "金融行业的ROI是多少？"],
        "财务": ["预算怎么编制？", "费用审批权限是什么？", "报销流程怎么走？"],
        "销售": ["销售业绩怎么考核？", "Pipeline覆盖倍数目标是多少？"],
        "实施": ["私有化部署有什么环境要求？", "实施流程分几个阶段？"],
        "合同": ["合同怎么分类？", "合同审批流程是什么？", "验收标准是什么？"],
        "应急": ["应急演练多久一次？", "数据安全事件怎么响应？"],
        "大事记": ["极光是什么时候成立的？", "B轮融了多少钱？"],
        "技术术语": ["RAG是什么意思？", "NL2SQL是什么？"],
    }

    candidates: list[str] = []
    for fname in file_names:
        # 去掉扩展名，用纯文件名匹配
        stem = Path(fname).stem
        for keyword, questions in templates.items():
            if keyword in stem:
                candidates.extend(questions)
                break

    # 如果知识库文件太少，补几个通用问题
    if len(candidates) < 4:
        fallback = [
            "请介绍一下极光科技这家公司",
            "公司有哪些核心产品？",
            "技术团队规模有多大？",
        ]
        candidates.extend(fallback)

    # 去重 + 洗牌 + 取前 4
    candidates = list(dict.fromkeys(candidates))
    random.shuffle(candidates)
    return candidates[:4]


# ==================== 初始化 Session State ====================

if "session_id" not in st.session_state:
    st.session_state["session_id"] = _new_session_id()

if "messages" not in st.session_state:
    st.session_state["messages"]: list[dict[str, str]] = []

if "rag" not in st.session_state:
    try:
        st.session_state["rag"] = RagService()
    except Exception as e:
        st.session_state["rag"] = None
        st.session_state["rag_init_error"] = str(e)

if "chat_file_path" not in st.session_state:
    st.session_state["chat_file_path"] = RagService.get_chat_history_path(
        st.session_state["session_id"]
    )


# ==================== 侧边栏 ====================

with st.sidebar:
    # 顶部品牌区
    st.markdown(
        "<div style='padding:12px 4px 16px 4px'>"
        "<span style='font-size:1.25rem;font-weight:700;color:#1e293b;'>⚡ 极光知识库</span>"
        "</div>",
        unsafe_allow_html=True,
    )

    # 新建对话按钮
    if st.button("＋ 新对话", use_container_width=True, type="primary"):
        if st.session_state["messages"]:
            RagService.save_chat_history(
                st.session_state["messages"],
                st.session_state["chat_file_path"],
            )
        st.session_state["session_id"] = _new_session_id()
        st.session_state["messages"] = []
        st.session_state["chat_file_path"] = RagService.get_chat_history_path(
            st.session_state["session_id"]
        )
        st.rerun()

    st.divider()

    # 历史对话列表
    st.markdown(
        "<p style='font-size:0.8rem;color:#94a3b8;margin:0 0 8px 0;'>历史对话</p>",
        unsafe_allow_html=True,
    )
    sessions = RagService.list_chat_sessions()

    if sessions:
        for s in sessions:
            # 加载对话的第一条消息作为标题
            msgs = RagService.load_chat_history(s["file_path"])
            title = _session_title(msgs) if msgs else "空对话"
            is_active = s["session_id"] == st.session_state["session_id"]

            btn_style = (
                "text-align:left;font-weight:600;"
                if is_active
                else "text-align:left;font-weight:400;color:#64748b;"
            )
            if st.button(
                title,
                key=s["session_id"],
                use_container_width=True,
                type="secondary" if not is_active else "primary",
            ):
                if st.session_state["messages"]:
                    RagService.save_chat_history(
                        st.session_state["messages"],
                        st.session_state["chat_file_path"],
                    )
                st.session_state["session_id"] = s["session_id"]
                st.session_state["chat_file_path"] = s["file_path"]
                st.session_state["messages"] = msgs
                st.rerun()
    else:
        st.caption("暂无历史对话")

    st.divider()

    # 底部信息
    rag_ref = st.session_state.get("rag")
    if rag_ref is not None:
        try:
            doc_count = rag_ref.vectorstore._collection.count()
        except Exception:
            doc_count = 0
        st.caption(f"📚 {doc_count} 个文档块 · Top-{rag_ref.retriever.search_kwargs.get('k','?')}")

    if st.button("🗑 清空当前对话", use_container_width=True):
        st.session_state["messages"] = []
        st.rerun()


# ==================== RAG 服务状态检查 ====================

if st.session_state["rag"] is None:
    error_msg = st.session_state.get("rag_init_error", "未知错误")
    st.error(f"⚠️ RAG 服务初始化失败: {error_msg}")
    st.stop()

rag: RagService = st.session_state["rag"]

try:
    doc_count = rag.vectorstore._collection.count()
except Exception:
    doc_count = 0


# ==================== 主区域 ====================

has_messages = len(st.session_state["messages"]) > 0

if not has_messages:
    # ── 欢迎页 ──
    st.markdown("<div class='welcome-box'>", unsafe_allow_html=True)
    st.markdown("<h2>⚡ 有什么可以帮助你的？</h2>", unsafe_allow_html=True)
    st.markdown(
        "<p>基于已构建的知识库进行智能问答，支持多轮对话</p>",
        unsafe_allow_html=True,
    )

    # 根据知识库文件自动生成建议问题
    kb = KnowledgeBase()
    suggestions = _generate_suggestions(kb.get_file_list())

    st.markdown("<div class='suggestion-row'>", unsafe_allow_html=True)
    for sug in suggestions:
        if st.button(sug, key=f"sug_{hash(sug)}"):
            st.session_state["messages"].append({"role": "user", "content": sug})
            with st.spinner("思考中..."):
                try:
                    result = rag.ask_with_sources(sug)
                    answer = result["answer"]
                    sources = result.get("sources", [])
                except Exception as e:
                    answer = f"出错了: {e}"
                    sources = []
            st.session_state["messages"].append(
                {"role": "assistant", "content": answer, "sources": sources}
            )
            RagService.save_chat_history(
                st.session_state["messages"],
                st.session_state["chat_file_path"],
            )
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

else:
    # ── 聊天消息区 ──
    st.markdown("<div class='chat-container'>", unsafe_allow_html=True)

    for msg in st.session_state["messages"]:
        if msg["role"] == "user":
            st.markdown(
                f"<div class='user-bubble'>{msg['content']}</div>",
                unsafe_allow_html=True,
            )
        else:
            # AI 消息 — 用原生 chat_message 保留 markdown 渲染
            with st.chat_message("assistant", avatar="⚡"):
                st.markdown(msg["content"])
                # 来源独立展示，不贴在回复正文里
                if msg.get("sources"):
                    src_files = [Path(s).name for s in msg["sources"]]
                    unique_src = list(dict.fromkeys(src_files))
                    st.caption("📖 参考：" + " · ".join(unique_src))

    st.markdown("</div>", unsafe_allow_html=True)

# ==================== 输入框 ====================

user_input = st.chat_input("向知识库提问…")

if user_input:
    # 添加用户消息
    st.session_state["messages"].append({"role": "user", "content": user_input})

    # 调用 RAG
    with st.spinner(""):
        result = rag.ask_with_sources(user_input)
        answer = result["answer"]
        sources = result.get("sources", [])

    # 保存回答（不含来源标签，来源单独展示）
    st.session_state["messages"].append(
        {"role": "assistant", "content": answer, "sources": sources}
    )

    # 持久化
    RagService.save_chat_history(
        st.session_state["messages"],
        st.session_state["chat_file_path"],
    )
    st.rerun()


# ==================== 底部状态 ====================
if has_messages:
    st.markdown(
        f"<div class='status-bar'>"
        f"极光 AI 知识库 · {doc_count} 个文档块 · "
        f"检索 Top-{rag.retriever.search_kwargs.get('k','?')} · "
        f"模型 {rag.llm.model_name}"
        f"</div>",
        unsafe_allow_html=True,
    )
