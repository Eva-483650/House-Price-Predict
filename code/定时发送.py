# 每隔一秒发送 1/10 的json数据
import time
import json
import os

file_path = os.path.join(os.path.dirname(__file__), 'result_unique_rows.json')
with open(file_path, mode="r", encoding="utf-8") as f:
    SOURCE_JSON = json.load(f)
JSON_SIZE = len(SOURCE_JSON)
PART_COUNT = 10


def send_json():
    return json.dumps(
        SOURCE_JSON[
            int(time.time()) * PART_COUNT % JSON_SIZE : 
            int(time.time()) * (PART_COUNT + JSON_SIZE // PART_COUNT) % JSON_SIZE
        ]
    )
