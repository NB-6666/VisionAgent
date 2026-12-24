import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).with_name("vision_agent.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    return conn

def init_db():
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS message (
                id INTEGER PRIMARY KEY,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        conn.commit()

    finally:
        conn.close()

def save_message(role, content):
    conn=get_connection()


    try:
        cursor = conn.cursor()

        current_time= datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        sql="""
                    INSERT INTO message (role, content, created_at)
                    VALUES (?, ?, ?)
                """
        data = (role,content, current_time)

        cursor.execute(sql,data)
        conn.commit()

    finally:
        conn.close()


def load_messages():

    conn = get_connection()

    try:
        cursor = conn.cursor()

        # 1. 执行查询
        cursor.execute("""
            SELECT role, content
            FROM message
            ORDER BY id ASC
        """)

        # 2. 获取查询结果
        rows = cursor.fetchall()

        # 3. 创建空列表
        messages = []

        # 4. 将元组转换为字典
        for row in rows:
            messages.append({
                "role":row[0],
                "content": row[1]
                })

        # 5. 返回消息列表
        return messages

    finally:
        conn.close()

def get_message_count():

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM message")


        # 3. 获取查询结果
        result = cursor.fetchone()[0]

        # 4. 返回整数类型的消息数量
        return result

    finally:
        conn.close()

def search_messages(keyword, limit=5):
    if not isinstance(keyword, str) or not keyword.strip():
        raise ValueError("关键词必须是非空字符串")
    if type(limit) is not int or not 1 <= limit <= 50:
        raise ValueError("查询数量必须是 1 到 50 之间的整数")

    conn = get_connection()
    try:
        cursor = conn.cursor()
        sql = """
        SELECT role, content
        FROM message
        WHERE content LIKE ?
        ORDER BY id DESC
        LIMIT ?
        """
        # 两个问号依次对应搜索模式和最大返回条数。
        data = (f"%{keyword.strip()}%", limit)
        cursor.execute(sql, data)
        rows = cursor.fetchall()
        results = []
        for row in rows:
            results.append({
                "role": row[0],
                "content": row[1]
            })

        return results


    finally:

        conn.close()


def save_turn(user_input, answer):
    """保存一轮完整的用户与AI对话。"""

    conn = get_connection()

    try:
        # 获取当前时间
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # SQL插入语句
        sql = """
            INSERT INTO message (role, content, created_at)
            VALUES (?, ?, ?)
        """

        # 在同一个数据库事务中保存两条消息
        with conn:
            conn.executemany(sql, [
                ("user", user_input, now),
                ("assistant", answer, now)
            ])

    finally:
        conn.close()

if __name__ == "__main__":

    init_db()

    count = get_message_count()
    results = search_messages("机器")

    for item in results:
        print(item)