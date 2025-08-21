# 每隔 7 秒发送 10% 的json数据，每次递增10%
import time
import json
import os
import pandas as pd
from openpyxl import Workbook

excel_to_json_path = os.path.join(os.path.dirname(__file__), "excel转json.py")

def ensure_data_xlsx_exists():
    excel_path = os.path.join(os.path.dirname(__file__), "data.xlsx")
    if not os.path.exists(excel_path):
        wb = Workbook()
        wb.create_sheet("Regions")
        wb.create_sheet("Risks")
        wb.create_sheet("Servers")
        wb.create_sheet("MapTop")
        if "Sheet" in wb.sheetnames:
            del wb["Sheet"]
        wb.save(excel_path)
        print(f"已创建新的 data.xlsx 文件: {excel_path}")

ensure_data_xlsx_exists()

try:
    df = pd.read_excel(os.path.join(os.path.dirname(__file__), 'coordinates_result_with_avg_price.xlsx'))
except FileNotFoundError:
    print("coordinates_result_with_avg_price.xlsx 文件不存在，请检查路径")
    df = pd.DataFrame(columns=["区县", "户型", "房龄", "经度", "纬度"])

excl_SIZE = len(df)
PART_COUNT = 10  # 每次10%
DELAY = 7

def send_excl():
    if df.empty:
        return pd.DataFrame()
    part_size = excl_SIZE // PART_COUNT
    batch = int(time.time() // DELAY) % PART_COUNT
    start = batch * part_size
    end = start + part_size
    res = df.iloc[start:end]
    return res

def count_size(current_data):
    count = {'户型一':0, '户型二':0, '户型三':0, '户型四':0,
            '户型五':0, '户型六':0, '户型七':0, '户型八':0}
    temp = {'1':'户型一', '2':'户型二', '3':'户型三', '4':'户型四',
            '5':'户型五', '6':'户型六', '7':'户型七', '8':'户型八'}
    for _, row in current_data.iterrows():
        house_type = row.get("户型")
        if pd.isna(house_type):
            continue
        if house_type > 8:
            house_type = 8
        house_type_str = str(int(house_type))
        count[temp[house_type_str]] += 1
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

def count_houses(current_data):
    chengdu_districts = [
        "锦江区", "青羊区", "金牛区", "武侯区", "成华区",
        "龙泉驿区", "青白江区", "新都区", "温江区", "双流区",
        "郫都区", "新津区", "都江堰市", "彭州市", "邛崃市",
        "崇州市", "简阳市", "金堂县", "大邑县", "蒲江县"
    ]
    count = {district: 0 for district in chengdu_districts}
    for _, row in current_data.iterrows():
        district = row.get("区县")
        if pd.isna(district):
            continue
        if district in count:
            count[district] += 1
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

def count_house_age_stages(current_data):
    if current_data.empty:
        return
    min_age = current_data['房龄'].min()
    max_age = current_data['房龄'].max()
    step = (max_age - min_age) / 6 if max_age > min_age else 1
    age_stages = {}
    temp = {}
    for i in range(6):
        start = int(min_age + i * step)
        end = int(min_age + (i + 1) * step)
        stage_name = f'房龄 {start}~{end}年'
        age_stages[stage_name] = 0
        temp[i] = (start, end, stage_name)
    for _, row in current_data.iterrows():
        age = row.get("房龄")
        if pd.isna(age):
            continue
        for i in range(6):
            start, end, stage_name = temp[i]
            if start <= age <= end:
                age_stages[stage_name] += 1
                break
        else:
            age_stages[temp[5][2]] += 1  # 边界情况放到最后一个区间

    servers_list = []
    for idx, (stage, value) in enumerate(age_stages.items(), start=1):
        servers_list.append({
            "id": idx,
            "name": stage,
            "value": value
        })

    df_servers = pd.DataFrame(servers_list)
    excel_path = os.path.join(os.path.dirname(__file__), "data.xlsx")
    with pd.ExcelWriter(
            excel_path,
            engine="openpyxl",
            mode="a",
            if_sheet_exists="replace"
    ) as writer:
        df_servers.to_excel(writer, sheet_name="Servers", index=False)
    if os.path.exists(excel_to_json_path):
        os.system(f'python "{excel_to_json_path}"')
    else:
        print("excel转json.py 文件不存在")

def count_map_top(current_data, update_count):
    """
    将当前批次数据中的经度和纬度写入 MapTop 工作表
    id = 更新次数 % 10，如果余数为 0，则写入 10
    """
    if current_data.empty:
        return
    id_value = update_count % 10
    if id_value == 0:
        id_value = 10

    df_map = pd.DataFrame({
        "Year": [id_value] * len(current_data),
        "Name": current_data["地区"].values,
        "Longitude": current_data["经度"].values,
        "Latitude": current_data["纬度"].values
    })

    excel_path = os.path.join(os.path.dirname(__file__), "data.xlsx")
    with pd.ExcelWriter(
        excel_path,
        engine="openpyxl",
        mode="a",
        if_sheet_exists="replace"
    ) as writer:
        df_map.to_excel(writer, sheet_name="MapTop", index=False)

    if os.path.exists(excel_to_json_path):
        os.system(f'python "{excel_to_json_path}"')
    else:
        print("excel转json.py 文件不存在")


if __name__ == "__main__":
    print("开始循环，每隔7秒更新一次JSON文件...")
    update_count = 0
    while True:
        update_count += 1
        current_data = send_excl()
        count_houses(current_data)
        count_house_age_stages(current_data)
        count_size(current_data)
        count_map_top(current_data, update_count)  # 新增：写入 MapTop
        print(f"{time.ctime()} 已更新JSON文件 (第 {update_count} 次)")
        time.sleep(DELAY)
