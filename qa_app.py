import streamlit as st
import time
from utils.logger_handler import logger
import uuid
import requests
import json
import os

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000/api/agent/chat")

st.title(body='客服')
st.divider()

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = str(uuid.uuid4())

if 'messages' not in st.session_state:
    st.session_state['messages'] = []

with st.sidebar:
    if st.button("新对话"):
        st.session_state['thread_id'] = str(uuid.uuid4())
        st.session_state['messages'] = []
        st.rerun()

# 循环输出消息聊天界面，防止消失
for message in st.session_state['messages']:
    st.chat_message(message['role']).write(message['content'])

# if 'agent' not in st.session_state:
#     st.session_state['agent'] = Agent()

# 用户输入框
query = st.chat_input()

if query:
    st.chat_message('user').write(query)
    st.session_state['messages'].append({'role': 'user', 'content': query})

    ai_res_list = []
    def capture(query, session_id, cache_list):
        try:
            resp = requests.post(
                API_URL,
                json={"message": query, "session_id": session_id},
                # stream=True 后，连接结束后必须关闭响应，否则连接可能泄漏。
                stream=True,         # 不要一次性把响应体全部读进内存，而是保持连接，边收边读。
                # 连接超时	建立 TCP 连接最多等 10 秒
                # 读取超时	等待服务器返回数据的最长 300 秒
                timeout=(10, 300),   
            )
            # 如果 HTTP 状态码表示错误（4xx 或 5xx），就抛出 HTTPError 异常；如果状态码正常（2xx/3xx），什么都不做。
            resp.raise_for_status()
            resp.encoding = "utf-8"
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"调用后端失败，请确认 FastAPI 已启动：{e}")

        try:
            # resp.iter_lines()作用：按行迭代响应体，而不是一次性读入内存。
            # decode_unicode=True作用：把每行的 bytes 解码成 str，用响应头的编码或 resp.encoding。
            for line in resp.iter_lines(decode_unicode=True):
                if not line or not line.startswith("data: "):
                    continue
                payload = line[len("data: "):]
                if payload == "[DONE]":
                    break
                data = json.loads(payload)
                if "error" in data:
                    raise RuntimeError(data["error"])
                content = data.get("content", "")
                cache_list.append(content)
                for char in content:
                    time.sleep(0.02)
                    yield char
        finally:
            resp.close()

    try:
        with st.spinner(text='模型思考中...'):
            st.chat_message('assistant').write_stream(capture(query, st.session_state['thread_id'], ai_res_list))
            content = ''.join(ai_res_list)
            st.session_state['messages'].append({'role': 'assistant', 'content': content})
        # 重跑脚本
        st.rerun()
    except Exception as e:
        logger.error(f"[前端qa]模型处理过程中出错：{str(e)}")
        st.error(body=f"[前端qa]模型处理过程中出错：{str(e)}")
        st.stop()