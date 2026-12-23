import sqlite3
from datetime import datetime

conn = sqlite3.connect("vision_agent.db")

cursor = conn.cursor()

role = "user"

content = "你好，我正在学习Agent开发"

current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

print("数据库连接成功")

sql = """
INSERT INTO message (role, content, created_at)
VALUES (?, ?, ?)
"""
cursor.execute("SELECT * FROM message ORDER BY id")

rows = cursor.fetchall()

print(rows)

conn.commit()

conn.close()
