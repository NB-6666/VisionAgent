import sqlite3

from openai import OpenAIError
from agent import VisionAgent
from tool_registry import TOOL_REGISTRY


def main():

    # 1. 初始化Agent
    try:
        agent = VisionAgent()

    except (sqlite3.Error, OpenAIError) as error:
        print("Agent初始化失败：", error)
        return

    # 2. 显示启动信息
    print("=" * 55)
    print("              Vision Agent")
    print("              智能机器视觉助手")
    print("=" * 55)

    print("当前模型：", agent.model)
    print("当前上下文消息数：", len(agent.messages))
    print("已注册工具数量：", len(TOOL_REGISTRY))

    print("可用工具：")

    for name in TOOL_REGISTRY:
        print(f"  - {name}")

    print("输入 exit 退出程序")
    print("=" * 55)

    # 3. 用户对话循环
    while True:

        try:
            user_input = input("\n你：").strip()

            if user_input.lower() == "exit":
                break

            if not user_input:
                continue

            # 4. 调用Agent
            answer = agent.chat(user_input)

            if answer is None:
                print("本轮没有获得有效回答，未保存")
                continue

            # 5. 输出回答和统计信息
            print("\nAI：", answer)

            print("-" * 45)

            print("本轮Token消耗：", agent.last_tokens)
            print("当前上下文消息数：", len(agent.messages))
            print("聊天记录已保存")

        # 6. 异常处理
        except OpenAIError as error:
            print("DeepSeek调用失败：", error)

        except sqlite3.Error as error:
            print("数据库操作异常：", error)

        except (KeyboardInterrupt, EOFError):
            break

    print("程序已退出")


if __name__ == "__main__":
    main()