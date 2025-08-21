# 每隔 3 秒发送 10% 的json数据，每次递增10%
import time
import json
import os
from flask import Flask, jsonify
from flask_cors import CORS
import pandas as pd
from openpyxl import Workbook

file_path = os.path.join(os.path.dirname(__file__), "data.xsxl")
# 确保 excel转json.py 文件存在
excel_to_json_path = os.path.join(os.path.dirname(__file__), "excel转json.py")
app = Flask(__name__)
CORS(app)  # 启用CORS

# 全局变量来跟踪当前的发送位置
current_position = 0

@app.route('/api/data')
def get_data():
    global current_position

    # 确保 data.xlsx 文件存在
    def ensure_data_xlsx_exists():
        excel_path = os.path.join(os.path.dirname(__file__), "data.xlsx")
        if not os.path.exists(excel_path):
            # 创建新的 Excel 文件
            wb = Workbook()
            # 创建必要的工作表
            wb.create_sheet("Regions")
            wb.create_sheet("Risks")
            # 删除默认的 Sheet 工作表（如果存在）
            if "Sheet" in wb.sheetnames:
                del wb["Sheet"]
            wb.save(excel_path)
            print(f"已创建新的 data.xlsx 文件: {excel_path}")

    # 确保文件存在
    ensure_data_xlsx_exists()

    # 读取 Excel 文件
    try:
        df = pd.read_excel('code/coordinates_result_cleaned.xlsx')
    except FileNotFoundError:
        print("coordinates_result_cleaned.xlsx 文件不存在，请检查路径")
        # 创建一个空的 DataFrame 作为备用
        df = pd.DataFrame(columns=["区县", "户型"])
        
    excl_SIZE = len(df)
    PART_COUNT = 30
    DELAY = 7

    # 假设要提取 '列名' 这一列，从 start 到 end 行（行号从 0 开始）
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
        """统计当前批次数据中各户型的数量，并覆盖到data.xlsx的risks工作表"""
        # 初始化户型数量统计字典
        count = {'户型一':0, '户型二':0, '户型三':0, '户型四':0, 
                '户型五':0, '户型六':0, '户型七':0, '户型八':0}
        temp = {'1':'户型一', '2':'户型二', '3':'户型三', '4':'户型四', 
                '5':'户型五', '6':'户型六', '7':'户型七', '8':'户型八'}
        
        # 获取当前批次数据
        current_data = send_excl()
        
        if current_data.empty:
            print("当前批次数据为空")
            return current_data

        # 统计各户型数量
        for _, row in current_data.iterrows():
            house_type = row.get("户型")  # 获取当前行的"户型"列值
            if pd.isna(house_type):
                continue
                
            if house_type > 8:
                house_type = 8
            house_type_str = str(int(house_type))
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
        excel_path = os.path.join(os.path.dirname(__file__), "data.xlsx")
        
        # 检查文件是否存在，决定使用哪种模式
        if os.path.exists(excel_path):
            # 文件存在，使用追加模式
            with pd.ExcelWriter(
                    excel_path,
                    engine="openpyxl",
                    mode="a",
                    if_sheet_exists="replace"
            ) as writer:
                df_serve.to_excel(writer, sheet_name="Risks", index=False)
        else:
            # 文件不存在，使用写入模式
            with pd.ExcelWriter(
                    excel_path,
                    engine="openpyxl",
                    mode="w"
            ) as writer:
                df_serve.to_excel(writer, sheet_name="Risks", index=False)
        
        if os.path.exists(excel_to_json_path):
            os.system(f'python "{excel_to_json_path}"')
        else:
            print("excel转json.py 文件不存在")
        return current_data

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
        
        if current_data.empty:
            print("当前批次数据为空")
            return current_data

        # 统计各区县房屋数量
        for _, row in current_data.iterrows():
            district = row.get("区县")  # 获取当前行的"区县"列值
            if pd.isna(district):
                continue
                
            if district in count:
                count[district] += 1

        # 打印统计结果
        print(f"\n{time.ctime()} - 当前批次数据统计：")
        for district, num in count.items():
            if num > 0:
                print(f"{district}：{num}套")

        # 转换数据格式为Regions表要求的结构（id、name、value）
        regions_list = []
        for idx, (district, value) in enumerate(count.items(), start=1):
            regions_list.append({
                "id": idx,  # 自增ID（1,2,3...）
                "name": district,  # 区县名称
                "value": value  # 房屋数量
            })

        # 创建DataFrame
        df_regions = pd.DataFrame(regions_list)
        excel_path = os.path.join(os.path.dirname(__file__), "data.xlsx")
        
        # 检查文件是否存在，决定使用哪种模式
        if os.path.exists(excel_path):
            # 文件存在，使用追加模式
            with pd.ExcelWriter(
                    excel_path,
                    engine="openpyxl",
                    mode="a",
                    if_sheet_exists="replace"
            ) as writer:
                df_regions.to_excel(writer, sheet_name="Regions", index=False)
        else:
            # 文件不存在，使用写入模式
            with pd.ExcelWriter(
                    excel_path,
                    engine="openpyxl",
                    mode="w"
            ) as writer:
                df_regions.to_excel(writer, sheet_name="Regions", index=False)
        
        if os.path.exists(excel_to_json_path):
            os.system(f'python "{excel_to_json_path}"')
        else:
            print("excel转json.py 文件不存在")
        return current_data
    def count_house_age_stages():
        # 统计当前批次数据中各房龄阶段的数量，并覆盖到data.xlsx的Servers工作表
        current_data = send_excl()  
        min_age = current_data['房龄'].min()
        max_age = current_data['房龄'].max()
        step = (max_age - min_age) / 6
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
            for i in range(6):
                start, end, stage_name = temp[i]
                if start <= age <= end:
                    age_stages[stage_name] += 1
                    break
            else:
                # 处理可能的边界情况
                age_stages[temp[5][2]] += 1  # 归到最后一个阶段

        # 打印统计结果
        print(f"\n{time.ctime()} - 当前批次数据房龄阶段统计：")
        for stage, num in age_stages.items():
            print(f"{stage}：{num}套")

        # 将统计结果写入data.xlsx的Servers工作表
        servers_list = []
        for idx, (stage, value) in enumerate(age_stages.items(), start=1):
            servers_list.append({
                "id": idx,
                "name": stage,
                "value": value
            })

        df_servers = pd.DataFrame(servers_list)

        # 写入Excel，仅覆盖Servers工作表，保留其他表
        excel_path = os.path.join(os.path.dirname(__file__), "data.xlsx")
        with pd.ExcelWriter(
                excel_path,
                engine="openpyxl",
                mode="a",  # 追加模式（配合if_sheet_exists实现替换）
                if_sheet_exists="replace"  # 若工作表存在则替换
        ) as writer:
            df_servers.to_excel(writer, sheet_name="Servers", index=False)  # 不写入索引
        if os.path.exists(excel_to_json_path):
            os.system(f'python "{excel_to_json_path}"')
        else:
            print("excel转json.py 文件不存在")
        return current_data  # 返回当前批次数据（可选）
    

    while True:
        try:
            count_houses()
            count_size()
            count_house_age_stages()
            time.sleep(DELAY)
            if os.path.exists(excel_to_json_path):
                os.system(f'python "{excel_to_json_path}"')
            else:
                print("excel转json.py 文件不存在")
        except Exception as e:
            print(f"发生错误: {e}")
            time.sleep(DELAY)

if __name__ == "__main__":
    print("Flask服务已启动，访问 http://localhost:5000/api/data 获取数据")
    app.run(host="0.0.0.0", port=5000, debug=True)