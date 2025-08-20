# 每隔一秒发送 1/10 的json数据
import time
import json

with open("result_unique_rows.json", "r", encoding="utf-8") as f:
    SOURCE_JSON = json.load(f)
JSON_SIZE = len(SOURCE_JSON)
PART_COUNT = 10


def send_json():
    return json.dumps(
        SOURCE_JSON[
            time.localtime * PART_COUNT % JSON_SIZE : time.localtime * PART_COUNT % JSON_SIZE
            + JSON_SIZE // PART_COUNT
        ]
    )
