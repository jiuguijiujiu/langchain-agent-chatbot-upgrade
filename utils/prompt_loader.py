from utils.path_tool import get_abs_path
from utils.config_handler import prompts_config
from utils.logger_handler import logger

# 加载系统提示词
def load_prompt(key: str) -> str:
    try:
        prompt_path =get_abs_path(prompts_config[key])
    except KeyError as e:
        logger.error(f"[load_prompt]在prompts.yml中没有{key}配置项")
        raise e

    try:
        with open(file=prompt_path, mode='r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        logger.error(f"[load_prompt]解析提示词出错，{str(e)}")
        raise e


rag_prompt = load_prompt("rag_summarize_prompt_path")
main_prompt = load_prompt("main_prompt_path")
report_prompt = load_prompt("report_prompt_path")