import pandas as pd
import numpy as np
import math

# ======================
# 1. 统计S_j (地块面积)
# ======================
def extract_S_j():
    # 读取附件1中的耕地数据
    df_land = pd.read_excel(r'D:\program8.16\data\附件1.xlsx', sheet_name='乡村的现有耕地')
    
    # 创建S_j字典 (地块名称 -> 面积)
    S_j = df_land.set_index('地块名称')['地块面积/亩'].to_dict()
    
    # 创建地块区域字典 (地块名称 -> 区域)
    region_mapping = {name: name[0] for name in df_land['地块名称']}
    
    # 创建地块类型字典 (地块名称 -> 地块类型)
    land_type_mapping = df_land.set_index('地块名称')['地块类型'].to_dict()
    
    # 创建区域到类型映射字典 (区域 -> 地块类型集合)
    region_to_types = {}
    for land, region in region_mapping.items():
        land_type = land_type_mapping[land]
        if region not in region_to_types:
            region_to_types[region] = set()
        region_to_types[region].add(land_type)
    
    return S_j, region_mapping, land_type_mapping, region_to_types

# ================================
# 2. 统计Request_{ik} (预期需量)
# ================================
def extract_Request_ik():
    # 读取需求数据
    df_demand = pd.read_excel('Request.xlsx')
    
    # 季度映射字典
    season_mapping = {
        '单季': 0,
        '第一季': 0,
        '第二季': 1
    }
    
    # 处理数据
    df_demand['季度'] = df_demand['种植季次'].map(season_mapping)
    demand_data = df_demand.groupby(['作物编号', '季度'])['种植面积（亩）'].sum().reset_index()
    
    # 创建Request_{ik}字典 (作物编号, 季度 -> 需求量)
    Request_ik = {}
    for _, row in demand_data.iterrows():
        key = (row['作物编号'], row['季度'])
        Request_ik[key] = row['种植面积（亩）']
    
    return Request_ik

# =================================================================
# 3. 统计Produce_{ijk} (亩产量) 和 Cost_{ijk} (成本) 和 Price_{ik} (价格)
# =================================================================
def extract_produce_cost_price():
    # 读取产量和价格数据
    df_yield_price = pd.read_excel(r'D:\program8.16\data\附件2.xlsx', sheet_name='2023年统计的相关数据')
    
    # 地块类型映射字典
    land_type_mapping = {
        '平旱地': 1,
        '梯田': 2,
        '山坡地': 3,
        '水浇地': 4,
        '普通大棚 ': 5,
        '智慧大棚': 6
    }
    
    # 季度映射字典
    season_mapping = {
        '单季': 0,
        '第一季': 0,
        '第二季': 1
    }
    
    # 处理数据
    df_yield_price['T_j'] = df_yield_price['地块类型'].map(land_type_mapping)
    df_yield_price['季度'] = df_yield_price['种植季次'].map(season_mapping)
    
    # 处理价格范围 (取平均值)
    def process_price_range(price_str):
        if isinstance(price_str, str) and '-' in price_str:
            parts = price_str.split('-')
            low = float(parts[0].strip())
            high = float(parts[1].strip())
            return (low + high) / 2
        try:
            return float(price_str)
        except:
            return np.nan
    
    # 应用价格处理函数
    df_yield_price['销售单价'] = df_yield_price['销售单价/(元/斤)'].apply(process_price_range)
    
    # 创建亩产量字典 (作物编号, 地块类型, 季度 -> 亩产量)
    type_based_yield = {}
    # 创建种植成本字典 (作物编号, 地块类型, 季度 -> 成本)
    type_based_cost = {}
    
    for _, row in df_yield_price.iterrows():
        if pd.notna(row['亩产量/斤']):
            key = (row['作物编号'], row['T_j'], row['季度'])
            type_based_yield[key] = row['亩产量/斤']
        
        if pd.notna(row['种植成本/(元/亩)']):
            key = (row['作物编号'], row['T_j'], row['季度'])
            type_based_cost[key] = row['种植成本/(元/亩)']
    
    # 补充智慧大棚第一季的数据（从普通大棚第一季复制）
    for key in list(type_based_yield.keys()):
        crop, land_type, season = key
        if land_type == 5 and season == 0:  # 普通大棚第一季
            new_key = (crop, 6, 0)  # 智慧大棚第一季
            if new_key not in type_based_yield:
                type_based_yield[new_key] = type_based_yield[key]
    
    for key in list(type_based_cost.keys()):
        crop, land_type, season = key
        if land_type == 5 and season == 0:  # 普通大棚第一季
            new_key = (crop, 6, 0)  # 智慧大棚第一季
            if new_key not in type_based_cost:
                type_based_cost[new_key] = type_based_cost[key]
    
    # 创建价格字典 (作物编号, 季度 -> 平均价格)
    Price_ik = {}
    for (crop, season), group in df_yield_price.groupby(['作物编号', '季度']):
        avg_price = group['销售单价'].mean()
        if not np.isnan(avg_price):
            Price_ik[(crop, season)] = avg_price
    
    return type_based_yield, type_based_cost, Price_ik

# ======================
# 主程序：执行所有统计
# ======================
if __name__ == "__main__":
    # 1. 统计地块面积S_j、区域映射、地块类型和区域类型映射
    S_j, region_mapping, land_type_mapping, region_to_types = extract_S_j()
    
    print("="*50)
    print("地块面积 S_j:")
    for land, area in S_j.items():
        print(f"{land}: {area}亩")
    
    print("\n地块区域:")
    for land, region in region_mapping.items():
        print(f"{land}: {region}")
    
    print("\n地块类型:")
    for land, land_type in land_type_mapping.items():
        print(f"{land}: {land_type}")
    
    print("\n区域类型映射:")
    for region, types in region_to_types.items():
        print(f"区域 {region}: {types}")
    
    # 2. 统计预期需量Request_{ik}
    Request_ik = extract_Request_ik()
    print("\n" + "="*50)
    print("预期需量 Request_{ik} (作物编号, 季度 -> 需量):")
    for (crop, season), demand in Request_ik.items():
        print(f"作物 {crop}, 季度 {season}: {demand:.2f}亩")
    
    # 3. 统计亩产量Produce_{ijk}、种植成本Cost_{ijk}和价格Price_{ik}
    type_based_yield, type_based_cost, Price_ik = extract_produce_cost_price()
    
    # 创建按区域统计的亩产量和成本字典
    Produce_ijk = {}
    Cost_ijk = {}
    
    # 区域到数字类型映射
    region_to_num_type = {
        'A': 1,  # 平旱地
        'B': 2,  # 梯田
        'C': 3,  # 山坡地
        'D': 4,  # 水浇地
        'E': 5,  # 普通大棚
        'F': 6   # 智慧大棚
    }
    
    # 将地块类型数据转换为区域数据
    # 方法1: 直接区域映射
    for (crop, land_type, season), yield_val in type_based_yield.items():
        # 找到该地块类型对应的区域
        region = [r for r, num in region_to_num_type.items() if num == land_type]
        if region:
            key = (crop, region[0], season)
            Produce_ijk[key] = yield_val
    
    for (crop, land_type, season), cost_val in type_based_cost.items():
        # 找到该地块类型对应的区域
        region = [r for r, num in region_to_num_type.items() if num == land_type]
        if region:
            key = (crop, region[0], season)
            Cost_ijk[key] = cost_val
    
    # 方法2: 确保所有区域都有数据
    # 为每个区域添加对应的类型数据
    for region, land_type_num in region_to_num_type.items():
        for (crop, land_type, season), yield_val in type_based_yield.items():
            if land_type == land_type_num:
                key = (crop, region, season)
                if key not in Produce_ijk:
                    Produce_ijk[key] = yield_val
        
        for (crop, land_type, season), cost_val in type_based_cost.items():
            if land_type == land_type_num:
                key = (crop, region, season)
                if key not in Cost_ijk:
                    Cost_ijk[key] = cost_val
    
    print("\n" + "="*50)
    print("亩产量 Produce_{ijk} (作物编号, 地块区域, 季度 -> 亩产量):")
    for key, yield_val in sorted(Produce_ijk.items(), key=lambda x: (x[0][0], x[0][1], x[0][2])):
        crop, region, season = key
        print(f"作物 {crop}, 区域 {region}, 季度 {season}: {yield_val}斤/亩")
    
    print("\n" + "="*50)
    print("种植成本 Cost_{ijk} (作物编号, 地块区域, 季度 -> 成本):")
    for key, cost_val in sorted(Cost_ijk.items(), key=lambda x: (x[0][0], x[0][1], x[0][2])):
        crop, region, season = key
        print(f"作物 {crop}, 区域 {region}, 季度 {season}: {cost_val:.2f}元/亩")
    
    print("\n" + "="*50)
    print("销售价格 Price_{ik} (作物编号, 季度 -> 平均价格):")
    sorted_keys = sorted(Price_ik.keys(), key=lambda x: (x[0], x[1]))
    for (crop, season) in sorted_keys:
        price = Price_ik[(crop, season)]
        print(f"作物 {crop}, 季度 {season}: {price:.2f}元/斤")
    
    # 保存结果到Excel文件
    with pd.ExcelWriter("统计结果.xlsx") as writer:
        pd.Series(S_j, name="地块面积").to_excel(writer, sheet_name="S_j")
        pd.Series(region_mapping, name="区域").to_excel(writer, sheet_name="region_mapping")
        pd.Series(land_type_mapping, name="地块类型").to_excel(writer, sheet_name="land_type_mapping")
        pd.Series(Request_ik, name="预期需量").to_excel(writer, sheet_name="Request_ik")
        pd.Series(Produce_ijk, name="亩产量").to_excel(writer, sheet_name="Produce_ijk")
        pd.Series(Cost_ijk, name="种植成本").to_excel(writer, sheet_name="Cost_ijk")
        pd.Series(Price_ik, name="销售价格").to_excel(writer, sheet_name="Price_ik")
    print("\n结果已保存到统计结果.xlsx")