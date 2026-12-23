import os
from dotenv import load_dotenv

from openai import OpenAI

load_dotenv()

api_key = os.getenv("DEEPSEEK_API_KEY")
base_url = os.getenv("DEEPSEEK_BASE_URL")
model = os.getenv("DEEPSEEK_MODEL")

client = OpenAI(
    api_key=api_key,
    base_url=base_url
)

messages = [
    {
        "role": "system",
        "content": "你是一名精通机器视觉和深度学习的老师，请用通俗易懂的语言回答问题。"
    }
]

while True:

    user_input = input("你： ").strip()

    if user_input.lower() == "exit":
        break

    elif not user_input:
         continue
    else:
        messages.append({
        "role":"user",
        "content":user_input
        })

        response = client.chat.completions.create(
        model=model,
        messages=messages,
        stream=False
        )

        answer = response.choices[0].message.content
        print(answer)
        messages.append({
        "role":"assistant",
        "content":answer
        })
        print("-" * 40)

        print("当前消息数量：", len(messages))
        print("输入Token：", response.usage.prompt_tokens)
        print("输出Token：", response.usage.completion_tokens)
        print("总Token：", response.usage.total_tokens)

        print("-" * 40)
