import os
import json
from dotenv import load_dotenv
from openai import OpenAI

from database import init_db, save_message, load_messages,get_message_count

init_db()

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

history = load_messages()

messages.extend(history)

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_message_count",
            "description": "查询SQLite数据库中已经保存的聊天消息总数量，包括用户消息和AI回复。当用户询问数据库中有多少条聊天记录时使用。",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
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
            tools=tools,
            tool_choice="auto",
            stream=False,
            extra_body={"thinking": {"type": "disabled"}}
        )
        message = response.choices[0].message


        if message.tool_calls:

            print("检测到模型请求调用工具")

            tool_messages = messages.copy()

            tool_messages.append(message)

            for tool_call in message.tool_calls:

                tool_name = tool_call.function.name

                tool_args = json.loads(tool_call.function.arguments)

                print("工具名称：", tool_name)
                print("工具参数：", tool_args)

                if tool_name == "get_message_count" and tool_args == {}:

                    result = get_message_count()

                    print("工具执行结果：", result)

                else:
                    result = "工具不存在或参数不正确"

                tool_messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result)
                })
            second_response = client.chat.completions.create(
                model=model,
                messages=tool_messages,
                tools=tools,
                tool_choice="none",
                stream=False,
                extra_body={"thinking": {"type": "disabled"}}
            )

            answer = second_response.choices[0].message.content

        else:
            answer = message.content
    print("AI：", answer)

    messages.append({
        "role": "assistant",
        "content": answer
    })

    save_message("user", user_input)
    save_message("assistant", answer)

        # answer = response.choices[0].message.content
        # print(answer)
        # messages.append({
        # "role":"assistant",
        # "content":answer
        # })
        # save_message("user", user_input)
        # save_message("assistant", answer)
        # print(f"成功加载 {len(history)} 条历史消息")




