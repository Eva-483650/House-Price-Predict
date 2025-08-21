import pandas as pd
import time
import json
import os
# 读取 Excel 文件
df = pd.read_excel('coordinates_result_cleaned.xlsx')
excl_SIZE = len(df)
PART_COUNT = 30
DELAY = 3
# 假设要提取 '列名' 这一列，从 start 到 end 行（行号从 0 开始）
def send_excl():
    start = int(time.time()) * excl_SIZE // PART_COUNT % excl_SIZE
    end = (
        int(time.time()) * excl_SIZE // PART_COUNT + excl_SIZE // PART_COUNT * DELAY
    ) % excl_SIZE
    if start > end:
        res = pd.concat([df.iloc[start:], df.iloc[:end]])
    else:
        res =  df.iloc[start:end]
    # print(str(start) + " " + str(end))
    # print(res[:1])
    return res







def count_size():
    """统计当前批次数据中各户型的数量，并覆盖到data.xlsx的risks工作表"""
    # 初始化户型数量统计字典
    count={'户型一':0,'户型二':0,'户型三':0,'户型四':0,'户型五':0,'户型六':0,'户型七':0,'户型八':0}
    temp={'1':'户型一','2':'户型二','3':'户型三','4':'户型四','5':'户型五','6':'户型六','7':'户型七','8':'户型八'}
    # 获取当前批次数据
    current_data = send_excl()

    # 统计各户型数量
    for _, row in current_data.iterrows():
        house_type = row.get("户型")  # 获取当前行的"户型"列值
        if house_type>8:
            house_type=8
        house_type_str = str(house_type)
        count[temp[house_type_str]] += 1
    # 打印统计结果
    print(f"\n{time.ctime()} - 当前批次数据户型统计：")
    for house_type, num in count.items():
        print(f"{house_type}：{num}套")

    # 将统计结果写入data.xlsx的Risks工作表
    risks_list = []
    for idx, (house_type, value) in enumerate(count.items(), start=1):
        risks_list.append({
            "id": idx,
            "name": house_type,
            "value": value
        })

    df_serve = pd.DataFrame(risks_list)

    # 3. 写入Excel，仅覆盖Regions工作表，保留其他表
    excel_path = os.path.join(os.path.dirname(__file__), "data.xlsx")
    with pd.ExcelWriter(
            excel_path,
            engine="openpyxl",
            mode="a",  # 追加模式（配合if_sheet_exists实现替换）
            if_sheet_exists="replace"  # 若工作表存在则替换
    ) as writer:
        df_serve.to_excel(writer, sheet_name="Risks", index=False)  # 不写入索引

    return current_data  # 返回当前批次数据（可选）



def count_houses():
    """统计当前批次数据中各区县的房屋数量，并覆盖到data.xlsx的Regions工作表"""
    # 成都所有区县列表
    chengdu_districts = [
        "锦江区", "青羊区", "金牛区", "武侯区", "成华区",
        "龙泉驿区", "青白江区", "新都区", "温江区", "双流区",
        "郫都区", "新津区", "都江堰市", "彭州市", "邛崃市",
        "崇州市", "简阳市", "金堂县", "大邑县", "蒲江县"
    ]
    # 初始化各区县数量为0
    count = {district: 0 for district in chengdu_districts}

    # 获取当前批次数据
    current_data = send_excl()
    # 统计各区县房屋数量
    for _, row in current_data.iterrows():
        district = row.get("区县")  # 获取当前行的"区县"列值
        if district in count:
            count[district] += 1

    # 打印统计结果
    print(f"\n{time.ctime()} - 当前批次数据统计：")
    for district, num in count.items():
        if num > 0:
            print(f"{district}：{num}套")

    # ########## 核心：将统计结果写入data.xlsx的Regions工作表 ##########
    # 1. 转换数据格式为Regions表要求的结构（id、name、value）
    regions_list = []
    for idx, (district, value) in enumerate(count.items(), start=1):
        regions_list.append({
            "id": idx,  # 自增ID（1,2,3...）
            "name": district,  # 区县名称
            "value": value  # 房屋数量
        })

    # 2. 创建DataFrame
    df_regions = pd.DataFrame(regions_list)

    # 3. 写入Excel，仅覆盖Regions工作表，保留其他表
    excel_path = os.path.join(os.path.dirname(__file__), "data.xlsx")
    with pd.ExcelWriter(
            excel_path,
            engine="openpyxl",
            mode="a",  # 追加模式（配合if_sheet_exists实现替换）
            if_sheet_exists="replace"  # 若工作表存在则替换
    ) as writer:
        df_regions.to_excel(writer, sheet_name="Regions", index=False)  # 不写入索引

    return current_data  # 返回当前批次数据（可选）


    # 运行excel转json.py（保留原逻辑）
os.system(f'python "{os.path.join(os.path.dirname(__file__), "excel转json.py")}"')
while(1):
    # res=send_excl()
    # if not res.empty:
    #     data = res['区县']  # 直接通过列名获取整列
    #     print(data)
    # else:
    #     print("没有提取到数据")
    count_houses()
    count_size()
    time.sleep(DELAY)