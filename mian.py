import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("DEEPSEEK_API_KEY")
base_url = os.getenv("DEEPSEEK_BASE_URL")
model = os.getenv("DEEPSEEK_MODEL")

print("密钥是否读取成功：", bool(api_key))
print("API 地址：", base_url)
print("模型名称：", model)
