from datetime import datetime


def get_current_time():

    # 获取电脑当前时间

    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return current_time