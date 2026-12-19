from rag.rag_service import RagService
from langchain_core.tools import tool
import random
from utils.path_tool import get_abs_path
from utils.config_handler import agent_config
import os
from utils.logger_handler import logger
import csv

rag_service = RagService()
@tool(description="从向量存储中检索参考资料")
def rag_summarize(query):
    return rag_service.rag(query)

@tool(description="获取用户所在城市的名称，以纯字符串形式返回")
def get_user_location() -> str:
    return random.choice(["深圳", "合肥", "杭州"])

@tool(description="获取指定城市的天气，以消息字符串的形式返回")
def get_weather(city: str) -> str:
    return f"城市{city}天气为晴天，气温26摄氏度，空气湿度50%，南风1级，AQI21，最近6小时降雨概率极低"

user_ids = ["1001", "1002", "1003", "1004", "1005", "1006", "1007", "1008", "1009", "1010",]
@tool(description="获取用户的ID，以纯字符串形式返回")
def get_user_id() -> str:
    return random.choice(user_ids)

month_arr = ["2025-01", "2025-02", "2025-03", "2025-04", "2025-05", "2025-06",
             "2025-07", "2025-08", "2025-09", "2025-10", "2025-11", "2025-12", ]
@tool(description="获取当前月份，以纯字符串形式返回")
def get_current_month() -> str:
    return random.choice(month_arr)

# 存储转换格式后的工作日志
external_data = {}
def generate_external_data():
    """
    {
        "user_id": {
            "month" : {"特征": xxx, "效率": xxx, ...}
            "month" : {"特征": xxx, "效率": xxx, ...}
            "month" : {"特征": xxx, "效率": xxx, ...}
            ...
        },
        "user_id": {
            "month" : {"特征": xxx, "效率": xxx, ...}
            "month" : {"特征": xxx, "效率": xxx, ...}
            "month" : {"特征": xxx, "效率": xxx, ...}
            ...
        },
        "user_id": {
            "month" : {"特征": xxx, "效率": xxx, ...}
            "month" : {"特征": xxx, "效率": xxx, ...}
            "month" : {"特征": xxx, "效率": xxx, ...}
            ...
        },
        ...
    }
    """
    if not external_data:
        external_data_path = get_abs_path(agent_config["external_data_path"])

        if not os.path.exists(external_data_path):
            raise FileNotFoundError(f"外部数据文件{external_data_path}不存在")

        with open(external_data_path, "r", encoding="utf-8-sig", newline="") as f:
            # `readlines()[1:]` 硬编码跳表头不好
            # for line in f.readlines()[1:]:
            # DictReader：将每一行转换为字典，键为表头，值为对应字段值
            for row in csv.DictReader(f):
                # 只要某个字段里带英文逗号（比如对比列里写了“较上月+5%,噪音更低”）整行就会错位
                # arr: list[str] = line.strip().split(",")

                # user_id: str = arr[0].replace('"', "")
                # feature: str = arr[1].replace('"', "")
                # efficiency: str = arr[2].replace('"', "")
                # consumables: str = arr[3].replace('"', "")
                # comparison: str = arr[4].replace('"', "")
                # time: str = arr[5].replace('"', "")

                user_id: str = row["用户ID"]        # Key 以 records.csv 表头为准
                feature: str = row["特征"]
                efficiency: str = row["清洁效率"]
                consumables: str = row["耗材"]
                comparison: str = row["对比"]
                time: str = row["时间"]

                if user_id not in external_data:
                    external_data[user_id] = {}

                external_data[user_id][time] = {
                    "特征": feature,
                    "效率": efficiency,
                    "耗材": consumables,
                    "对比": comparison,
                }
@tool(description="从外部系统中获取指定用户在指定月份的使用记录，以纯字符串形式返回， 如果未检索到返回空字符串")
def fetch_external_data(user_id: str, month: str) -> str:
    generate_external_data()
    try:
        return str(external_data[user_id][month])
    except KeyError:
        logger.warning(f"[fetch_external_data]未能检索到用户：{user_id}在{month}的使用记录数据")
        return ""

# 系统与报告提示词之间的切换
@tool(description="无入参，无返回值，调用后触发中间件自动为报告生成的场景动态注入上下文信息，为后续提示词切换提供上下文信息")
def fill_context_for_report():
    return "fill_context_for_report已调用"