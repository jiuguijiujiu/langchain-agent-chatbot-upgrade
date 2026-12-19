from fastapi import APIRouter
from agent.agent_model import Agent
from schema.agent import ChatRequest
from fastapi.responses import StreamingResponse
import json
from utils.logger_handler import logger

router = APIRouter(prefix="/api/agent", tags=["Agent"])

# 进程级单例：共享同一个 checkpointer
agent = Agent()

def sse_event(payload: dict) -> str:
    # chunk 里带`\n`，会导致换行，裸拼进`data:` 会破坏 SSE 分帧。
    # 用json.dumps 转换为 JSON 字符串，再拼进`data:`。
    # json.dumps 会将换行符 `\n` 转义为 '\' + 'n' 两个普通字符，不会破坏 SSE 分帧。
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"       

def event_stream(message: str, session_id: str):
    try:
        for chunk in agent.stream_output(message, session_id):
            yield sse_event({"content": chunk})
    except Exception as e:
        logger.error(f"[API /chat] 流式输出出错: {e}", exc_info=True)
        yield sse_event({"error": str(e)})
    yield "data: [DONE]\n\n"

@router.post("/chat")
def chat(req: ChatRequest):
        return StreamingResponse(
        event_stream(req.message, req.session_id),      
        media_type="text/event-stream",                 # 告诉浏览器/客户端：这是一个 SSE 事件流，不是普通 JSON，也不是普通文本。
        headers={
            "Cache-Control": "no-cache",                # 这是 HTTP 缓存控制头，含义：不要缓存这个响应，每次都从服务器拿最新数据。
            "X-Accel-Buffering": "no",                  # 这是 Nginx 专用的响应头，含义：告诉 Nginx 不要缓冲这个响应，收到多少就立即转发给客户端多少。
        },
    )