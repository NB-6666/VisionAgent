from openai import OpenAI

from config import API_KEY, BASE_URL, MODEL, MAX_STEPS

from prompts import SYSTEM_PROMPT

from database import init_db, load_messages, save_turn

from tool_registry import tools, execute_tool

class VisionAgent:

    def __init__(self):

        # 初始化数据库
        init_db()

        # 创建大模型客户端
        self.client = OpenAI(
            api_key=API_KEY,
            base_url=BASE_URL
        )

        # 设置模型名称
        self.model = MODEL

        # 设置最大执行轮数
        self.max_steps = MAX_STEPS

        # 记录最近一次任务的Token消耗
        self.last_tokens = 0

        # 加载工具列表
        self.tools = tools

        # 初始化对话上下文
        self.messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]

        # 加载数据库中的历史记录
        history = load_messages()

        self.messages.extend(history)
    def _call_model(self, messages, tool_choice="auto"):
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            tools=self.tools,
            tool_choice=tool_choice,
            stream=False,
            extra_body={
                "thinking": {
                    "type": "disabled"
                }
            }
        )
        return response
    
    def _run_agent_loop(self, user_input):
        """执行一次完整的Agent任务，返回最终回答和Token消耗。"""

        # 1. 创建本次任务的临时上下文
        tool_messages = self.messages.copy()

        tool_messages.append({
            "role": "user",
            "content": user_input
        })

        # 2. 初始化Token统计
        total_tokens = 0

        # 3. Agent决策循环
        for step in range(self.max_steps):

            print(f"\n正在执行第 {step + 1} 轮决策")

            # 判断是否为最后一轮
            is_last_step = step == self.max_steps - 1

            # 4. 调用大模型
            response = self._call_model(
                messages=tool_messages,
                tool_choice="none" if is_last_step else "auto"
            )

            # 5. 累计Token消耗
            if response.usage:
                total_tokens += response.usage.total_tokens

            # 6. 获取模型返回的消息
            message = response.choices[0].message

            # 7. 不需要调用工具，返回最终回答
            if not message.tool_calls:

                return message.content, total_tokens

            # 8. 防止超过最大执行轮数
            if is_last_step:

                print("已达到最大执行轮数")

                break

            # 9. 保存大模型的工具调用请求
            tool_messages.append(message)

            # 10. 遍历并执行所有工具
            for tool_call in message.tool_calls:

                tool_content = execute_tool(tool_call)

                # 11. 将工具执行结果反馈给大模型
                tool_messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": tool_content
                })

        # 12. 循环结束后仍未取得有效回答
        return None, total_tokens
    def _save_history(self, user_input, answer):

        # 1. 保存到SQLite数据库
        save_turn(user_input, answer)

        # 2. 更新内存中的聊天记录
        self.messages.extend([
            {
                "role": "user",
                "content": user_input
            },
            {
                "role": "assistant",
                "content": answer
            }
        ])

    def chat(self, user_input):

        
        self.last_tokens = 0

        
        user_input = user_input.strip()

        # 3. 检查用户输入
        if not user_input:
            return None

        # 4. 执行Agent决策循环
        answer, self.last_tokens = self._run_agent_loop(user_input)

        # 5. 检查最终回答是否有效
        if not answer or not answer.strip():
            return None

        # 6. 保存聊天记录
        self._save_history(user_input, answer)

        # 7. 返回最终回答
        return answer


if __name__ == "__main__":

    agent = VisionAgent()

    print("Agent初始化成功")

    print("当前上下文消息数量：", len(agent.messages))

    while True:

        user_input = input("\n你：").strip()

        if user_input.lower() == "exit":
            print("程序已退出")
            break

        # 调用统一对话接口
        answer = agent.chat(user_input)

        if answer is None:
            print("输入为空或未获得有效回答")
            continue

        print("\nAI：", answer)

        print("-" * 45)

        print("本次Token消耗：", agent.last_tokens)

        print("当前上下文消息数量：", len(agent.messages))

        print("聊天记录已保存")