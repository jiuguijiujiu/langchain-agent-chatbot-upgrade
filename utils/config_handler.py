import yaml
from utils.path_tool import get_abs_path
import os
from utils.logger_handler import logger


# str 转为 字典
def load_config(config_path: str, encoding: str='utf-8') -> dict:
    config_abs_path = get_abs_path(config_path)
    if not os.path.exists(config_abs_path):
        logger.error(f'[配置加载]文件{config_abs_path}不存在')
        raise FileNotFoundError(f"配置文件不存在，请检查路径: {config_abs_path}")

    try:
        with open(file=config_abs_path, mode='r', encoding=encoding) as f:
            # return yaml.load(stream=f, Loader=yaml.FullLoader)
            config = yaml.safe_load(stream=f)
            return config if config is not None else {}
    except yaml.YAMLError as e:
        logger.error(f'[配置加载]YAML解析失败: {config_abs_path}, 错误: {e}')
        raise


model_config = load_config('config/model.yml')
chroma_config = load_config('config/chroma.yml')
prompts_config = load_config('config/prompts.yml')
agent_config = load_config('config/agent.yml')
app_config = load_config('config/app.yml')