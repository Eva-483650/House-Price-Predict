# 每隔 3 秒发送 10% 的json数据，每次递增10%
import time
import json
import os
from flask import Flask, jsonify
from flask_cors import CORS
import pandas as pd
from openpyxl import Workbook

file_path = os.path.join(os.path.dirname(__file__), "data.xlsx")
excel_to_json_path = os.path.join(os.path.dirname(__file__), "excel转json.py")
app = Flask(__name__)
CORS(app)  # 启用CORS

# 全局变量来跟踪当前的发送位置
current_position = 0

# 确保 data.xlsx 文件存在
def ensure_data_xlsx_exists():
    excel_path = os.path.join(os.path.dirname(__file__), "data.xlsx")
    if not os.path.exists(excel_path):
        wb = Workbook()
        wb.create_sheet("Regions")
        wb.create_sheet("Risks")
        if "Sheet" in wb.sheetnames:
            del wb["Sheet"]
        wb.save(excel_path)
        print(f"已创建新的 data.xlsx 文件: {excel_path}")

ensure_data_xlsx_exists()

# 读取 Excel 文件
try:
    df = pd.read_excel(os.path.join(os.path.dirname(__file__), 'coordinates_result_cleaned.xlsx'))
except FileNotFoundError:
    print("coordinates_result_cleaned.xlsx 文件不存在，请检查路径")
    df = pd.DataFrame(columns=["区县", "户型"])

excl_SIZE = len(df)
PART_COUNT = 30
DELAY = 3

def send_excl():
    if df.empty:
        return pd.DataFrame()
    start = int(time.time()) * excl_SIZE // PART_COUNT % excl_SIZE
    end = (
        int(time.time()) * excl_SIZE // PART_COUNT + excl_SIZE // PART_COUNT * DELAY
    ) % excl_SIZE
    if start > end:
        res = pd.concat([df.iloc[start:], df.iloc[:end]])
    else:
        res = df.iloc[start:end]
    return res

def count_size():
    count = {'户型一':0, '户型二':0, '户型三':0, '户型四':0,
            '户型五':0, '户型六':0, '户型七':0, '户型八':0}
    temp = {'1':'户型一', '2':'户型二', '3':'户型三', '4':'户型四',
            '5':'户型五', '6':'户型六', '7':'户型七', '8':'户型八'}
    current_data = send_excl()
    if current_data.empty:
        print("当前批次数据为空")
        return current_data
    for _, row in current_data.iterrows():
        house_type = row.get("户型")
        if pd.isna(house_type):
            continue
        if house_type > 8:
            house_type = 8
        house_type_str = str(int(house_type))
        count[temp[house_type_str]] += 1
    print(f"\n{time.ctime()} - 当前批次数据户型统计：")
    for house_type, num in count.items():
        print(f"{house_type}：{num}套")
    risks_list = []
    for idx, (house_type, value) in enumerate(count.items(), start=1):
        risks_list.append({
            "id": idx,
            "name": house_type,
            "value": value
        })
    df_serve = pd.DataFrame(risks_list)
    excel_path = os.path.join(os.path.dirname(__file__), "data.xlsx")
    with pd.ExcelWriter(
            excel_path,
            engine="openpyxl",
            mode="a",
            if_sheet_exists="replace"
    ) as writer:
        df_serve.to_excel(writer, sheet_name="Risks", index=False)
    if os.path.exists(excel_to_json_path):
        os.system(f'python "{excel_to_json_path}"')
    else:
        print("excel转json.py 文件不存在")
    return current_data

def count_houses():
    chengdu_districts = [
        "锦江区", "青羊区", "金牛区", "武侯区", "成华区",
        "龙泉驿区", "青白江区", "新都区", "温江区", "双流区",
        "郫都区", "新津区", "都江堰市", "彭州市", "邛崃市",
        "崇州市", "简阳市", "金堂县", "大邑县", "蒲江县"
    ]
    count = {district: 0 for district in chengdu_districts}
    current_data = send_excl()
    if current_data.empty:
        print("当前批次数据为空")
        return current_data
    for _, row in current_data.iterrows():
        district = row.get("区县")
        if pd.isna(district):
            continue
        if district in count:
            count[district] += 1
    print(f"\n{time.ctime()} - 当前批次数据统计：")
    for district, num in count.items():
        if num > 0:
            print(f"{district}：{num}套")
    regions_list = []
    for idx, (district, value) in enumerate(count.items(), start=1):
        regions_list.append({
            "id": idx,
            "name": district,
            "value": value
        })
    df_regions = pd.DataFrame(regions_list)
    excel_path = os.path.join(os.path.dirname(__file__), "data.xlsx")
    with pd.ExcelWriter(
            excel_path,
            engine="openpyxl",
            mode="a",
            if_sheet_exists="replace"
    ) as writer:
        df_regions.to_excel(writer, sheet_name="Regions", index=False)
    if os.path.exists(excel_to_json_path):
        os.system(f'python "{excel_to_json_path}"')
    else:
        print("excel转json.py 文件不存在")
    return current_data

@app.route('/api/data')
def get_data():
    # 每次请求只处理一次数据并返回最新 JSON
    count_houses()
    count_size()
    json_file_path = os.path.join(os.path.dirname(__file__), "data.json")
    if os.path.exists(json_file_path):
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return jsonify(data)
    else:
        return jsonify({"error": "data.json 文件不存在"})

if __name__ == "__main__":
    print("Flask服务已启动，访问 http://localhost:5000/api/data 获取数据")
    app.run(host="0.0.0.0", port=5000, debug=True)