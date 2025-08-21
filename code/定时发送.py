# 每隔 7 秒发送 10% 的json数据，每次递增10%
import time
import json
import os
import pandas as pd
from openpyxl import Workbook

excel_to_json_path = os.path.join(os.path.dirname(__file__), "excel转json.py")
template_path = os.path.join(os.path.dirname(__file__), "template.json")  # 添加template路径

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

try:
    df = pd.read_excel(os.path.join(os.path.dirname(__file__), 'coordinates_result_with_avg_price.xlsx'))
except FileNotFoundError:
    print("coordinates_result_with_avg_price.xlsx 文件不存在，请检查路径")
    df = pd.DataFrame(columns=["区县", "户型", "房龄", "经度", "纬度"])  # 确保包含经纬度列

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

def count_house_age_stages():
        # 统计当前批次数据中各房龄阶段的数量，并覆盖到data.xlsx的Servers工作表
        current_data = send_excl()  
        if current_data.empty:
            return
        min_age = current_data['房龄'].min()
        max_age = current_data['房龄'].max()
        step = (max_age - min_age) / 6 if (max_age - min_age) !=0 else 1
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
                age_stages[temp[5][2]] += 1  # 归到最后一个阶段

        print(f"\n{time.ctime()} - 当前批次数据房龄阶段统计：")
        for stage, num in age_stages.items():
            print(f"{stage}：{num}套")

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


# 新增函数：更新template.json的mapData
def update_template_map_data(current_data, batch):
    if not os.path.exists(template_path):
        print("template.json 文件不存在，请检查路径")
        return

    # 读取template.json
    with open(template_path, 'r', encoding='utf-8') as f:
        try:
            template = json.load(f)
        except json.JSONDecodeError:
            print("template.json 格式错误，无法解析")
            return

    # 将年份替换为10%批次标识（1-10）
    template['mapData']['voltageLevel'] = [str(i) for i in range(1, 11)]
    current_batch = str(batch + 1)  # 批次从1开始编号

    # 提取区县经纬度和数量统计
    chengdu_districts = [
        "锦江区", "青羊区", "金牛区", "武侯区", "成华区",
        "龙泉驿区", "青白江区", "新都区", "温江区", "双流区",
        "郫都区", "新津区", "都江堰市", "彭州市", "邛崃市",
        "崇州市", "简阳市", "金堂县", "大邑县", "蒲江县"
    ]
    district_stats = {district: {"count": 0, "lon": None, "lat": None} for district in chengdu_districts}

    # 统计当前批次数据
    for _, row in current_data.iterrows():
        district = row.get("区县")
        if pd.isna(district) or district not in district_stats:
            continue
        
        # 更新数量
        district_stats[district]["count"] += 1
        
        # 记录经纬度（只保留第一个有效值）
        if not district_stats[district]["lon"] and not district_stats[district]["lat"]:
            district_stats[district]["lon"] = row.get("经度") or 0
            district_stats[district]["lat"] = row.get("纬度") or 0

    # 更新categoryData（各区县数量）
    template['mapData']['categoryData'][current_batch] = [
        {
            "name": district,
            "value": stats["count"]
        } for district, stats in district_stats.items()
    ]

    # 更新topData（前10区县的经纬度和数量）
    sorted_districts = sorted(
        district_stats.items(),
        key=lambda x: x[1]["count"],
        reverse=True
    )[:10]  # 取前10

    template['mapData']['topData'][current_batch] = [
        {
            "name": district,
            "value": [
                stats["lon"] or 0,
                stats["lat"] or 0,
                stats["count"]
            ]
        } for district, stats in sorted_districts
    ]

    # 保存更新后的template.json
    with open(template_path, 'w', encoding='utf-8') as f:
        json.dump(template, f, ensure_ascii=False, indent=2)
    print(f"已更新template.json的mapData（批次：{current_batch}）")


if __name__ == "__main__":
    print("开始循环，每隔7秒更新一次数据...")
    while True:
        current_data = send_excl()
        batch = int(time.time() // DELAY) % PART_COUNT  # 获取当前批次
        count_houses(current_data)
        count_house_age_stages() 
        count_size(current_data)
        update_template_map_data(current_data, batch)  # 调用新增函数
        print(f"{time.ctime()} 数据更新完成\n")
        time.sleep(DELAY)