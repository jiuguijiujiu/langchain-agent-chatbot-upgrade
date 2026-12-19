import streamlit as st
from rag.knowledge_base import KnowledgeBase
from utils.config_handler import app_config
from utils.logger_handler import logger

st.title(body="上传知识到知识库吧！")
st.divider()

# 上传知识入口
uploaded_file = st.file_uploader(
    label="请选择要上传的文件！[txt]",
    type=app_config["upload_file_type"],
    accept_multiple_files=False
)

# 创建知识库对象
if 'knowledge_base' not in st.session_state:
    st.session_state['knowledge_base'] = KnowledgeBase()

# 如果上传文件
if uploaded_file is not None:
    # 展示文件信息
    file_name = uploaded_file.name
    file_type = uploaded_file.type
    file_size = uploaded_file.size / 1024
    st.subheader(body=f"文件名：{file_name}")
    st.write(f"文件类型：{file_type} | 文件大小：{file_size:.2f}KB")

    # 提取文件内容
    try:
        file_text = uploaded_file.getvalue().decode('utf-8')
    except UnicodeDecodeError:
        logger.error(f"[前端上传文件]文件内容包含非UTF-8编码字符，无法上传：{file_name}")
        st.error(body="[前端上传文件]文件内容包含非UTF-8编码字符，无法上传")
        st.stop()


    # 文件内容上传知识库
    try:
        with st.spinner(text="上传文件内容到知识库中"):
            result = st.session_state['knowledge_base'].store_text(file_text=file_text, file_name=file_name)
            st.write(result)
            logger.info(f"[前端上传文件] {result}")
            
    except Exception as e:
        logger.error(f"[前端上传文件]上传文件 {file_name} 到知识库时出错：{e}")
        st.error(body=f"[前端上传文件]上传文件 {file_name} 到知识库时出错：{e}")
        st.stop()