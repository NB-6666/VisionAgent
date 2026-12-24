import os
import json
import sqlite3
from config import API_KEY, BASE_URL, MODEL, MAX_STEPS
from prompts import SYSTEM_PROMPT
from tool_registry import tools, TOOL_REGISTRY, execute_tool
from openai import OpenAI, OpenAIError
from database import (
    init_db,
    save_message,
    load_messages,
    get_message_count,
    search_messages
)


client = OpenAI(
    api_key=API_KEY,
    base_url=BASE_URL
)


init_db()

messages = [
    {
        "role": "system",
        "content": SYSTEM_PROMPT
    }
]


history = load_messages()

messages.extend(history)


print("=" * 55)
print("               Vision Agent V0.5")
print("               智能机器视觉助手")
print("=" * 55)

print(f"当前模型：{MODEL}")
print(f"历史消息数量：{len(history)}")
print(f"已注册工具数量：{len(TOOL_REGISTRY)}")

print("可用工具：")

for name in TOOL_REGISTRY:
    print(f"  - {name}")

print("输入 exit 退出程序")

print("=" * 55)


while True:
    try:
        user_input = input("\n你：").strip()

        if user_input.lower() == "exit":
            print("程序已退出")
            break
        if not user_input:
            continue

        user_message = {"role": "user", "content": user_input}

        # 9.1 每个问题只复制一次历史。工具请求和结果只在本次任务内保留。
        tool_messages = messages.copy()
        tool_messages.append(user_message)
        total_tokens = 0
        answer = None

        # 9.2 Agent 循环。每次请求都会带上此前各轮的工具结果。
        for step in range(MAX_STEPS):
            print(f"\n正在执行第 {step + 1} 轮决策")
            is_last_step = (step == MAX_STEPS - 1)
            response = client.chat.completions.create(
                model=MODEL,
                messages=tool_messages,
                tools=tools,
                tool_choice="none" if is_last_step else "auto",
                stream=False,
                extra_body={"thinking": {"type": "disabled"}}
            )

            if response.usage:
                total_tokens += response.usage.total_tokens

            message = response.choices[0].message

            # 9.3 收到最终回答后只退出决策循环，外层聊天循环继续运行。
            if not message.tool_calls:
                answer = message.content
                break

            if is_last_step:
                print("已达到决策轮数上限，停止执行工具。")
                break

            # 9.4 先记录模型的整批请求，再为每个调用 ID 追加一条结果。
            # 失败的工具也要回传错误，所有结果齐全后才进入下一轮。
            tool_messages.append(message)
            for tool_call in message.tool_calls:
                tool_content = execute_tool(tool_call)
                tool_messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": tool_content
                })

        # 9.5 只保存用户输入和最终回答，不保存中间的工具消息。
        if not answer or not answer.strip():
            print("本轮没有收到有效的文本回答，未保存本轮对话。")
            continue

        print("\nAI：", answer)
        messages.append(user_message)
        messages.append({"role": "assistant", "content": answer})

        save_message("user", user_input)
        save_message("assistant", answer)

        print("-" * 45)
        print(f"当前上下文消息数量：{len(messages)}")
        print(f"本轮总Token消耗：{total_tokens}")
        print("聊天记录已保存")

    except OpenAIError as error:
        print("\nDeepSeek API调用失败：", error)
    except sqlite3.Error as error:
        print("\n数据库操作异常：", error)
    except (KeyboardInterrupt, EOFError):
        print("\n程序已停止")
        break
