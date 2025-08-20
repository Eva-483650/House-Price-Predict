# 每隔 3 秒发送 1/10 的json数据
import time
import json
import os

file_path = os.path.join(os.path.dirname(__file__), "data.json")
with open(file_path, mode="r", encoding="utf-8") as f:
    SOURCE_JSON = json.load(f)
JSON_SIZE = len(SOURCE_JSON)
PART_COUNT = 30
DELAY = 3


def send_json():
    start = int(time.time()) * JSON_SIZE // PART_COUNT % JSON_SIZE
    end = (
        int(time.time()) * JSON_SIZE // PART_COUNT + JSON_SIZE // PART_COUNT * DELAY
    ) % JSON_SIZE
    if start > end:
        res = SOURCE_JSON[start:] + SOURCE_JSON[:end]
    else:
        res = SOURCE_JSON[start:end]
    # print(str(start) + " " + str(end))
    # print(res[:1])










    # 运行 "excel转json.py" 文件
    os.system(f'python "{os.path.join(os.path.dirname(__file__), "excel转json.py")}"')


    return res


# while True:
#     send_json()
#     time.sleep(DELAY)
