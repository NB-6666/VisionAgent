import os
from dotenv import load_dotenv


# 加载环境变量
load_dotenv()


# DeepSeek配置
API_KEY = os.getenv("DEEPSEEK_API_KEY")

BASE_URL = os.getenv("DEEPSEEK_BASE_URL")

MODEL = os.getenv("DEEPSEEK_MODEL")


# Agent最大执行轮数
MAX_STEPS = 5


# 检查配置
if not API_KEY or not BASE_URL or not MODEL:

    raise ValueError("请检查.env文件中的API配置")