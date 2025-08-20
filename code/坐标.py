#需要数据与该代码处于同一文件夹

import time
import requests
import pandas as pd
import os

# 调用高德地图 API 的函数
def gaode(addr, key="e93a80b0f64d9cb11f054d427d46543d"):
    if not addr or str(addr).strip() == "":
        return None

    # 给地址自动加上“成都市”前缀
    full_addr = f"成都市{addr}"

    url = "https://restapi.amap.com/v3/geocode/geo"
    para = {
        "address": full_addr,
        "key": key,
        "output": "JSON"
    }
    try:
        req = requests.get(url, params=para, timeout=5).json()
        if req["status"] == "1" and req["geocodes"]:
            return req["geocodes"][0]["location"]  # 返回 "经度,纬度"
        else:
            print(f"查询失败: {full_addr}, info={req.get('info')}")
            return None
    except Exception as e:
        print(f"请求错误: {full_addr}, 错误={e}")
        return None


def process_excel(filename, address_col, key="e93a80b0f64d9cb11f054d427d46543d"):
    # 当前脚本同目录下的文件
    filepath = os.path.join(os.path.dirname(__file__), filename)
    df = pd.read_excel(filepath)

    print("原始列名：", df.columns.tolist())

    coords = []
    for addr in df[address_col]:
        coords.append(gaode(addr, key=key))
        time.sleep(0.35)

    # 新增“坐标”列
    df["坐标"] = coords

    # 保存到当前目录
    output_path = os.path.join(os.path.dirname(__file__), ("coordinate_") + filename)
    df.to_excel(output_path, index=False)
    print("处理完成，结果已保存到：", output_path)


# 使用示例
process_excel("result_unique_rows.xlsx", address_col="地区", key="e93a80b0f64d9cb11f054d427d46543d")
