import json
import sqlite3

from tools import get_current_time

from database import (
    get_message_count,
    search_messages
)



tools = [


    {
        "type": "function",
        "function": {
            "name": "get_message_count",

            "description": (
                "查询SQLite数据库中已经保存的聊天消息总数量，"
                "包括用户消息和AI回复。"
                "当用户询问数据库中有多少条聊天记录时使用。"
            ),

            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
                "additionalProperties": False
            }
        }
    },

    # --------------------------------------------------
    # 工具二：获取当前时间
    # --------------------------------------------------

    {
        "type": "function",
        "function": {
            "name": "get_current_time",

            "description": (
                "获取当前电脑的本地日期和时间。"
                "当用户询问当前时间、日期时使用。"
            ),

            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
                "additionalProperties": False
            }
        }
    },

    # --------------------------------------------------
    # 工具三：根据关键词查询历史消息
    # --------------------------------------------------

    {
        "type": "function",
        "function": {
            "name": "search_messages",

            "description": (
                "搜索SQLite数据库中已经保存的历史聊天记录。"
                "当用户要求查找、搜索或回顾之前讨论过的内容时使用。"
                "根据用户提供的关键词进行查询，"
                "按照消息编号从新到旧返回匹配结果。"
            ),

            "parameters": {

                "type": "object",

                "properties": {

                    "keyword": {
                        "type": "string",

                        "description": (
                            "需要搜索的关键词。"
                            "例如用户说查询最近10条关于PyTorch的记录，"
                            "则提取PyTorch作为关键词。"
                        )
                    },

                    "limit": {
                        "type": "integer",

                        "description": (
                            "用户希望查询的最大记录数量。"
                            "如果用户没有指定数量，"
                            "则省略此参数，默认查询5条。"
                        ),

                        "minimum": 1,
                        "maximum": 50
                    }
                },

                "required": ["keyword"],

                "additionalProperties": False
            }
        }
    }
]


TOOL_REGISTRY = {
    "get_message_count": get_message_count,
    "get_current_time": get_current_time,
    "search_messages": search_messages
}



def execute_tool(tool_call):
    """执行一次已注册的工具调用，返回可放进 tool 消息的文本。"""
    tool_name = tool_call.function.name
    raw_args = tool_call.function.arguments
    print("工具名称：", tool_name)
    print("原始参数：", raw_args)

    tool_func = TOOL_REGISTRY.get(tool_name)
    if tool_func is None:
        return "工具不存在，无法执行"

    try:
        tool_args = json.loads(raw_args)
    except (json.JSONDecodeError, TypeError):
        return "工具参数不是有效的 JSON"

    if not isinstance(tool_args, dict):
        return "工具参数必须是 JSON 对象"

    if tool_name == "search_messages":
        keyword = tool_args.get("keyword")
        limit = tool_args.get("limit", 5)
        if not isinstance(keyword, str) or not keyword.strip():
            return "关键词必须是非空字符串"
        if type(limit) is not int or not 1 <= limit <= 50:
            return "查询数量必须是 1 到 50 之间的整数"

    print("解析后的参数：", tool_args)
    try:
        result = tool_func(**tool_args)
    except (TypeError, ValueError) as error:
        print("工具参数错误：", error)
        return "工具调用失败，请检查参数名称、类型和取值范围"
    except sqlite3.Error as error:
        print("数据库操作失败：", error)
        return "数据库查询失败"

    print("工具执行结果：", result)
    if isinstance(result, str):
        return result
    return json.dumps(result, ensure_ascii=False)

