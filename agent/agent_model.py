from langchain.agents import create_agent
from langchain_core.messages import AIMessage, AIMessageChunk
# from langgraph.checkpoint.memory import InMemorySaver
import sqlite3
from langgraph.checkpoint.sqlite import SqliteSaver
from utils.model_factory import chat_model
from agent.agent_tool import (rag_summarize, get_weather, get_user_location, get_user_id,
                                    get_current_month, fetch_external_data, fill_context_for_report)
from utils.path_tool import get_abs_path
from utils.prompt_loader import main_prompt
from agent.agent_middleware import before_model_logger, wrap_tool_call, dynamic_prompt
from utils.logger_handler import logger

_checkpointer = None
def get_checkpointer() -> SqliteSaver:
    global _checkpointer
    if _checkpointer is None:
        db_path = get_abs_path("storage/checkpoints.sqlite")
        conn = sqlite3.connect(db_path, check_same_thread=False)
        _checkpointer = SqliteSaver(conn)
    return _checkpointer

class Agent:
    def __init__(self):
        # 创建agent对象
        self.agent = create_agent(
            model = chat_model,
            tools = [rag_summarize, get_weather, get_user_location, get_user_id,
                    get_current_month, fetch_external_data, fill_context_for_report],
            system_prompt = main_prompt,
            middleware = [before_model_logger, wrap_tool_call, dynamic_prompt],
            # checkpointer = InMemorySaver()
            checkpointer = get_checkpointer()
            )

    # 接收问题，返回ai回复结果，mode="messages"
    def stream_output(self, query, thread_id: str):
        input_dict = {
            'messages': [
                {'role': 'user', 'content': query}
            ]
        }

        config = {"configurable": {"thread_id": thread_id}}

        # 调用agent对象，并且创建标记'report'
        try:
            for chunk, metadata in self.agent.stream(input=input_dict, stream_mode="messages", context={'report': False}, config=config):

                # 只保留模型节点产出的 AI token（过滤掉 HumanMessageChunk 和 ToolMessageChunk）
                if not isinstance(chunk, AIMessageChunk):
                    continue
                
                # 先打印确认节点名，create_agent 里通常是 "model"
                if metadata.get("langgraph_node") != "model":
                    continue

                # 跳过模型决定调用工具的那段（可按需保留思考文本）
                if getattr(chunk, "tool_call_chunks", None):
                    continue

                if chunk.content:
                    yield chunk.content
            logger.info("Stream output complete")
        except Exception as e:
            logger.error(f"Error in stream_output: {e}", exc_info=True)
            raise

if __name__ == '__main__':
    agent = Agent()

    for chunk in agent.stream_output("机器人充不进电怎么办？", "test_user"):
        print(chunk, end="", flush=True)