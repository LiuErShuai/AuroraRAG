"""
知识库文件上传界面
使用 Streamlit 实现文件上传、去重、知识库构建

streamlit run app_file_uploader.py

"""

import os
import sys

import streamlit as st

# 确保项目根目录在 Python 路径中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rag.knowledge_base import KnowledgeBase

# ==================== 页面配置 ====================
st.set_page_config(
    page_title="知识库管理",
    page_icon="📚",
    layout="wide",
)

# ==================== 全局 CSS 样式 ====================
st.markdown(
    """
<style>
    /* 卡片容器 */
    .card {
        background: linear-gradient(135deg, #f5f7fa 0%, #ffffff 100%);
        border: 1px solid #e0e5ec;
        border-radius: 16px;
        padding: 28px 32px;
        margin: 12px 0;
        box-shadow: 0 2px 12px rgba(0,0,0,0.04);
        transition: box-shadow 0.2s;
    }
    .card:hover {
        box-shadow: 0 4px 20px rgba(0,0,0,0.08);
    }

    /* 区域分割标题 */
    .section-title h3 {
        font-size: 1.3rem !important;
        font-weight: 700 !important;
        color: #2c3e50 !important;
    }

    /* 彩色度量卡片 */
    .metric-card {
        text-align: center;
        padding: 24px 16px;
        border-radius: 14px;
        background: #ffffff;
        border: 1px solid #e8ecf1;
        box-shadow: 0 1px 6px rgba(0,0,0,0.03);
        transition: transform 0.15s;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 16px rgba(0,0,0,0.06);
    }
    .metric-number {
        font-size: 2.2rem;
        font-weight: 800;
        color: #1a73e8;
        line-height: 1.2;
    }
    .metric-number.accent-green { color: #0d9488; }
    .metric-number.accent-purple { color: #7c3aed; }
    .metric-label {
        font-size: 0.9rem;
        color: #64748b;
        margin-top: 6px;
    }

    /* 文件列表项 */
    .file-chip {
        display: inline-block;
        background: #f1f5f9;
        color: #334155;
        padding: 6px 14px;
        border-radius: 20px;
        margin: 4px 6px;
        font-size: 0.88rem;
        border: 1px solid #e2e8f0;
    }

    /* 上传区域 */
    .upload-zone {
        border: 2px dashed #cbd5e1;
        border-radius: 16px;
        background: #fafbfc;
        padding: 40px 24px;
        text-align: center;
        margin: 8px 0 20px 0;
    }
    .upload-zone:hover {
        border-color: #94a3b8;
        background: #f8fafc;
    }

    /* 处理结果消息 */
    .result-msg {
        padding: 10px 18px;
        border-radius: 10px;
        margin: 6px 0;
        font-size: 0.95rem;
    }
    .result-msg.success {
        background: #f0fdf4;
        border-left: 4px solid #22c55e;
        color: #166534;
    }
    .result-msg.failure {
        background: #fef2f2;
        border-left: 4px solid #ef4444;
        color: #991b1b;
    }

    /* 底部栏 */
    .footer-bar {
        text-align: center;
        padding: 16px 0;
        color: #94a3b8;
        font-size: 0.85rem;
    }

    /* 信息提示条 */
    .info-banner {
        background: #eff6ff;
        border: 1px solid #bfdbfe;
        border-radius: 12px;
        padding: 14px 20px;
        color: #1e40af;
        font-size: 0.92rem;
        text-align: center;
    }
</style>
""",
    unsafe_allow_html=True,
)

# ==================== 初始化 KnowledgeBase ====================
if "kb" not in st.session_state:
    st.session_state["kb"] = KnowledgeBase()

if "uploader_key" not in st.session_state:
    st.session_state["uploader_key"] = 0  # 用于清空上传组件

kb: KnowledgeBase = st.session_state["kb"]

# ==================== 页面标题 ====================
st.markdown(
    "<div style='text-align: center; padding: 20px 0 8px 0;'>"
    "<h1 style='margin: 0; font-size: 2.4rem; font-weight: 800; color: #1e293b;'>📚 知识库管理</h1>"
    "<p style='margin-top: 8px; font-size: 1rem; color: #64748b;'>上传文件 · 自动向量化 · 构建智能知识库</p>"
    "</div>",
    unsafe_allow_html=True,
)

# ==================== 知识库状态概览 ====================
st.markdown(
    "<div class='section-title' style='text-align: center; margin-top: 24px;'>"
    "<h3>📊 知识库状态</h3></div>",
    unsafe_allow_html=True,
)

doc_count = kb.get_document_count()
# 获取文档块总数
file_list = kb.get_file_list()
# 获取上传文件数

metric_col1, metric_col2, metric_col3 = st.columns(3)

with metric_col1:
    st.markdown(
        f"<div class='metric-card'>"
        f"<div class='metric-number'>{doc_count}</div>"
        f"<div class='metric-label'>📊 文档块总数</div>"
        f"</div>",
        unsafe_allow_html=True,
    )
with metric_col2:
    st.markdown(
        f"<div class='metric-card'>"
        f"<div class='metric-number accent-green'>{len(file_list)}</div>"
        f"<div class='metric-label'>📄 已入库文件数</div>"
        f"</div>",
        unsafe_allow_html=True,
    )
with metric_col3:
    st.markdown(
        "<div class='metric-card'>"
        "<div class='metric-number accent-purple'>ChromaDB</div>"
        "<div class='metric-label'>💾 向量存储引擎</div>"
        "</div>",
        unsafe_allow_html=True,
    )

# 已入库文件列表
st.markdown("<br>", unsafe_allow_html=True)
if file_list:
    with st.expander("📋 展开已入库文件列表", expanded=False):
        chips_html = "<div style='text-align: center; padding: 8px;'>"
        for fname in file_list:
            chips_html += f"<span class='file-chip'>📄 {fname}</span>"
        chips_html += "</div>"
        st.markdown(chips_html, unsafe_allow_html=True)
else:
    st.markdown(
        "<div class='info-banner'>📭 暂无已入库文件，请在下方上传文件开始构建知识库</div>",
        unsafe_allow_html=True,
    )

# ==================== 文件上传区域 ====================
st.markdown("<div style='margin-top: 32px;'></div>", unsafe_allow_html=True)
st.markdown(
    "<div class='section-title' style='text-align: center;'>"
    "<h3>📤 上传文件</h3></div>",
    unsafe_allow_html=True,
)

# 上传卡片容器
supported_types = ["PDF", "TXT", "CSV", "JSON"]
type_tags = " · ".join([f"{t}" for t in supported_types])
st.markdown(
    f"<p style='text-align: center; color: #64748b; margin-bottom: 12px;'>"
    f"支持格式：{type_tags}</p>",
    unsafe_allow_html=True,
)

# 上传框标签行（标签文字 + 清空按钮右对齐）
label_col, clear_col = st.columns([3, 1])
with label_col:
    st.markdown(
        "<p style='margin:0;font-size:0.9rem;color:#475569;'>点击或拖拽文件到此处</p>",
        unsafe_allow_html=True,
    )
with clear_col:
    st.markdown(
        """<style>
        .clear-btn-wrap button {
            background: #fff5f5 !important; border: 1px solid #fecaca !important;
            color: #dc2626 !important; font-weight: 600 !important;
        }
        .clear-btn-wrap button:hover {
            background: #fef2f2 !important; border-color: #f87171 !important;
            color: #b91c1c !important;
            box-shadow: 0 0 0 3px rgba(220,38,38,0.1) !important;
        }
        </style>""",
        unsafe_allow_html=True,
    )
    st.markdown('<div class="clear-btn-wrap">', unsafe_allow_html=True)
    clear_clicked = st.button("🗑 清空选择", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

uploaded_files = st.file_uploader(
    "点击或拖拽文件到此处",
    type=["pdf", "txt", "csv", "json"],
    accept_multiple_files=True,
    key=f"file_uploader_{st.session_state['uploader_key']}",
    label_visibility="collapsed",
)

if clear_clicked:
    st.session_state["uploader_key"] += 1
    st.rerun()

# 开始入库按钮（上传框正下方）
btn_c1, btn_c2, btn_c3 = st.columns([1, 3, 1])
with btn_c2:
    submit_clicked = st.button(
        "🚀 开始入库", type="primary", use_container_width=True, disabled=not uploaded_files
    )

if uploaded_files and not submit_clicked and not clear_clicked:
    st.caption(f"已选择 {len(uploaded_files)} 个文件，点击「开始入库」提交")

st.markdown("</div>", unsafe_allow_html=True)

# ==================== 处理逻辑 ====================
if uploaded_files and submit_clicked:
    import time

    start_time = time.time()
    results: list[tuple[str, str, bool]] = []
    success_count = 0
    fail_count = 0

    with st.spinner("⏳ 正在处理文件，请稍候..."):
        progress_bar = st.progress(0, text="准备中...")
        for i, uploaded_file in enumerate(uploaded_files):
            file_name = uploaded_file.name
            progress_bar.progress(
                (i + 1) / len(uploaded_files),
                text=f"正在处理: {file_name}",
            )
            file_content = uploaded_file.read()
            success, message = kb.add_file(file_name, file_content)
            results.append((file_name, message, success))
            if success:
                success_count += 1
            else:
                fail_count += 1
        progress_bar.empty()

    elapsed = time.time() - start_time

    # 存入 session_state，确保 rerun 后仍然可见
    st.session_state["last_results"] = {
        "results": results,
        "success_count": success_count,
        "fail_count": fail_count,
        "elapsed": elapsed,
    }

    # 入库完成后自动清空已选文件
    st.session_state["uploader_key"] += 1
    st.rerun()

# ==================== 持久化展示上一次入库结果 ====================
last = st.session_state.get("last_results")
if last:
    results = last["results"]
    success_count = last["success_count"]
    fail_count = last["fail_count"]
    elapsed = last["elapsed"]

    st.markdown("<div style='margin-top: 28px;'></div>", unsafe_allow_html=True)
    st.markdown(
        "<div class='section-title' style='text-align: center;'>"
        "<h3>📋 处理结果</h3></div>",
        unsafe_allow_html=True,
    )

    r_col1, r_col2, r_col3 = st.columns(3)
    with r_col1:
        st.markdown(
            f"<div class='metric-card'>"
            f"<div class='metric-number accent-green'>{success_count}</div>"
            f"<div class='metric-label'>✅ 成功入库</div>"
            f"</div>",
            unsafe_allow_html=True,
        )
    with r_col2:
        st.markdown(
            f"<div class='metric-card'>"
            f"<div class='metric-number' style='color: #ef4444;'>{fail_count}</div>"
            f"<div class='metric-label'>❌ 失败 / 跳过</div>"
            f"</div>",
            unsafe_allow_html=True,
        )
    with r_col3:
        st.markdown(
            f"<div class='metric-card'>"
            f"<div class='metric-number' style='color: #6366f1;'>{elapsed:.1f}s</div>"
            f"<div class='metric-label'>⏱ 总用时</div>"
            f"</div>",
            unsafe_allow_html=True,
        )

    if fail_count == 0:
        st.success(f"🎉 全部 {success_count} 个文件成功入库，共耗时 {elapsed:.1f} 秒")
    elif success_count == 0:
        st.error(f"❌ 全部 {fail_count} 个文件入库失败，共耗时 {elapsed:.1f} 秒")
    else:
        st.warning(f"✅ {success_count} 个成功 / ❌ {fail_count} 个失败，共耗时 {elapsed:.1f} 秒")

    if fail_count > 0:
        st.markdown("#### ❌ 失败详情")
        for file_name, message, ok in results:
            if not ok:
                st.markdown(
                    f"<div class='result-msg failure'>{message}</div>",
                    unsafe_allow_html=True,
                )
    if success_count > 0:
        st.markdown("#### ✅ 成功详情")
        for file_name, message, ok in results:
            if ok:
                st.markdown(
                    f"<div class='result-msg success'>{message}</div>",
                    unsafe_allow_html=True,
                )

# ==================== 底部信息 ====================
st.markdown("<div style='margin-top: 40px;'></div>", unsafe_allow_html=True)
st.divider()
st.markdown(
    "<div class='footer-bar'>"
    "📌 MD5 去重 → 文本切块 → 向量化 → ChromaDB 持久存储 &nbsp;|&nbsp; "
    "调参请修改 <code>config/config_data.py</code>"
    "</div>",
    unsafe_allow_html=True,
)
