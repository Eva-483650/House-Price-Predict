import pulp
import pandas as pd
import numpy as np
import math
from collections import defaultdict
import time
from itertools import product

# 1. 数据准备
def load_data():
    # 地块面积
    S_j = pd.read_excel('统计结果.xlsx', sheet_name='S_j', index_col=0, header=0).squeeze().to_dict()
    
    # 地块类型映射
    land_type_mapping = pd.read_excel('统计结果.xlsx', sheet_name='land_type_mapping', index_col=0, header=0).squeeze().to_dict()
    
    # 区域映射 (用于获取地块种类)
    region_mapping = pd.read_excel('统计结果.xlsx', sheet_name='region_mapping', index_col=0, header=0).squeeze().to_dict()
    
    # 预期需量
    Request_ik = {}
    request_df = pd.read_excel('统计结果.xlsx', sheet_name='Request_ik', index_col=[0, 1], header=0)
    for idx, row in request_df.iterrows():
        Request_ik[idx] = row.iloc[0]
    
    # 亩产量
    Produce_ijk = {}
    produce_df = pd.read_excel('统计结果.xlsx', sheet_name='Produce_ijk', index_col=[0, 1, 2], header=0)
    for idx, row in produce_df.iterrows():
        Produce_ijk[idx] = row.iloc[0]
    
    # 种植成本
    Cost_ijk = {}
    cost_df = pd.read_excel('统计结果.xlsx', sheet_name='Cost_ijk', index_col=[0, 1, 2], header=0)
    for idx, row in cost_df.iterrows():
        Cost_ijk[idx] = row.iloc[0]
    
    # 销售价格
    Price_ik = {}
    price_df = pd.read_excel('统计结果.xlsx', sheet_name='Price_ik', index_col=[0, 1], header=0)
    for idx, row in price_df.iterrows():
        Price_ik[idx] = row.iloc[0]
    
    # 创建地块类型到数字的映射
    land_type_to_num = {
        '平旱地': 1,
        '梯田': 2,
        '山坡地': 3,
        '水浇地': 4,
        '普通大棚': 5,
        '智慧大棚': 6
    }
    T_j = {j: land_type_to_num[land_type] for j, land_type in land_type_mapping.items()}
    
    return S_j, land_type_mapping, region_mapping, Request_ik, Produce_ijk, Cost_ijk, Price_ik, T_j

# 2. 模型构建与求解
def solve_model(S_j, land_type_mapping, region_mapping, Request_ik, Produce_ijk, Cost_ijk, Price_ik, T_j):
    # 初始化模型
    model = pulp.LpProblem("Crop_Planning", pulp.LpMinimize)
    
    # 地块列表
    J = list(S_j.keys())
    # 年份 (2024-2030)
    T = list(range(2024, 2031))
    # 季度 (0:第一季, 1:第二季)
    I = [0, 1]
    # 作物列表 (1-41)
    K = list(range(1, 42))
    
    # 划分地块类型
    open_lands = [j for j in J if land_type_mapping[j] in ['平旱地', '梯田', '山坡地', '水浇地']]
    greenhouse_lands = [j for j in J if land_type_mapping[j] in ['普通大棚', '智慧大棚']]
    
    # 定义决策变量
    # 种植面积
    X = {}
    for t in T:
        for i in I:
            for j in J:
                for k in K:
                    # 露天耕地使用整数变量
                    if j in open_lands:
                        X[t, i, j, k] = pulp.LpVariable(
                            f"X_{t}_{i}_{j}_{k}", 
                            lowBound=0,
                            cat='Integer'
                        )
                    # 大棚使用连续变量，但会添加0.3的倍数约束
                    else:  # j in greenhouse_lands
                        X[t, i, j, k] = pulp.LpVariable(
                            f"X_{t}_{i}_{j}_{k}", 
                            lowBound=0,
                            cat='Continuous'
                        )
    
    # 销售量
    Z = pulp.LpVariable.dicts(
        "Z", 
        ((t, i, k) for t in T for i in I for k in K),
        lowBound=0,
        cat='Continuous'
    )
    
    # 是否种植 (0-1变量)
    Y = pulp.LpVariable.dicts(
        "Y", 
        ((t, i, j, k) for t in T for i in I for j in J for k in K),
        cat='Binary'
    )
    
    # 设置目标函数: 最小化净支出 (总成本 - 总收入)
    revenue = pulp.lpSum(
        Price_ik.get((k, i), 0) * Z[t, i, k] 
        for t in T for i in I for k in K
        if (k, i) in Price_ik
    )
    
    cost = pulp.lpSum(
        Cost_ijk.get((k, region_mapping[j], i), 0) * X[t, i, j, k] 
        for t in T for i in I for j in J for k in K 
        if (k, region_mapping[j], i) in Cost_ijk
    )
    
    model += cost - revenue, "Net_Expenditure"
    
    # 添加约束
    # 约束1: 每个地块每季种植总面积不超过地块面积
    for t in T:
        for i in I:
            for j in J:
                model += pulp.lpSum(
                    X[t, i, j, k] for k in K
                ) <= S_j[j], f"Land_area_{t}_{i}_{j}"
    
    # 约束3: 销售量不超过总产量和预期销售量 (滞销约束)
    for t in T:
        for i in I:
            for k in K:
                # 计算总产量
                total_production = pulp.lpSum(
                    Produce_ijk.get((k, region_mapping[j], i), 0) * X[t, i, j, k] 
                    for j in J 
                    if (k, region_mapping[j], i) in Produce_ijk
                )
                
                # 销售量不能超过总产量
                model += Z[t, i, k] <= total_production, f"Sales_vs_production_{t}_{i}_{k}"
                
                # 销售量不能超过预期销售量
                if (k, i) in Request_ik:
                    model += Z[t, i, k] <= Request_ik[(k, i)], f"Sales_vs_demand_{t}_{i}_{k}"
    
    # 约束6: 地块类型对作物的限制
    for t in T:
        for i in I:
            for j in J:
                T_j_val = T_j[j]
                for k in K:
                    # T_j=1,2,3 (平旱地、梯田、山坡地): 只能种粮食作物(1-15)
                    if T_j_val in [1, 2, 3]:
                        if k not in range(1, 16):
                            model += Y[t, i, j, k] == 0, f"Land_type_restrict_{t}_{i}_{j}_{k}"
                    
                    # T_j=4 (水浇地)
                    elif T_j_val == 4:
                        # 第一季: 只能种水稻(16)或蔬菜(17-34)
                        if i == 0:
                            if k not in [16] + list(range(17, 35)):
                                model += Y[t, i, j, k] == 0, f"Land_type_restrict_{t}_{i}_{j}_{k}"
                        # 第二季: 只能种蔬菜(17-34)或食用菌(35-37)
                        else:
                            if k not in range(17, 38):
                                model += Y[t, i, j, k] == 0, f"Land_type_restrict_{t}_{i}_{j}_{k}"
                    
                    # T_j=5 (普通大棚)
                    elif T_j_val == 5:
                        # 第一季: 只能种蔬菜(17-34)
                        if i == 0:
                            if k not in range(17, 35):
                                model += Y[t, i, j, k] == 0, f"Land_type_restrict_{t}_{i}_{j}_{k}"
                        # 第二季: 只能种食用菌(35-41)
                        else:
                            if k not in range(35, 42):
                                model += Y[t, i, j, k] == 0, f"Land_type_restrict_{t}_{i}_{j}_{k}"
                    
                    # T_j=6 (智慧大棚): 只能种蔬菜(17-34)
                    elif T_j_val == 6:
                        if k not in range(17, 35):
                            model += Y[t, i, j, k] == 0, f"Land_type_restrict_{t}_{i}_{j}_{k}"
    
    # 约束8: 重茬约束 (同一作物不能连续种植)
    # 注意: 这里只处理智慧大棚(T_j=6)的重茬约束
    for t in T:
        for j in J:
            if T_j[j] == 6:  # 智慧大棚
                for k in range(17, 38):  # 作物17-37
                    # 同一年同一地块不能同时种植第一季和第二季
                    model += Y[t, 0, j, k] + Y[t, 1, j, k] <= 1, f"No_consecutive_same_crop_{t}_{j}_{k}_same_year"
                    
                    # 今年第一季和去年第二季不能同时种植
                    if t > min(T):
                        model += Y[t, 0, j, k] + Y[t-1, 1, j, k] <= 1, f"No_consecutive_same_crop_{t}_{j}_{k}_cross_year1"
                    
                    # 今年第二季和明年第一季不能同时种植
                    if t < max(T):
                        model += Y[t, 1, j, k] + Y[t+1, 0, j, k] <= 1, f"No_consecutive_same_crop_{t}_{j}_{k}_cross_year2"

    
    # 添加模型诊断信息
    print(f"模型变量数: {len(model.variables())}")
    print(f"模型约束数: {len(model.constraints)}")
    
    # 求解模型
    print("开始求解模型...")
    start_time = time.time()
    
    # 使用CBC求解器 - 延长求解时间
    solver = pulp.PULP_CBC_CMD(timeLimit=7200, msg=True, threads=4)  # 120分钟限制
    model.solve(solver)
    
    end_time = time.time()
    print(f"求解完成，耗时: {end_time - start_time:.2f}秒")
    
    # 检查求解状态
    status = pulp.LpStatus[model.status]
    print(f"求解状态: {status}")
    
    if status == 'Optimal':
        print(f"最优解找到，净支出: {pulp.value(model.objective)}")
        
        # 创建结果DataFrame
        results = []
        for t in T:
            for i in I:
                for j in J:
                    for k in K:
                        x_val = pulp.value(X[t, i, j, k])
                        if x_val is not None and x_val > 1e-6:  # 忽略微小值
                            results.append({
                                '年份': t,
                                '季度': i,
                                '地块': j,
                                '作物': k,
                                '种植面积': round(x_val, 2)  # 保留两位小数
                            })
        
        # 转换为DataFrame
        result_df = pd.DataFrame(results)
        
        return model, result_df
    else:
        # 尝试诊断不可行原因
        print("未找到最优解，尝试诊断...")
        if status == 'Infeasible':
            # 创建简化模型诊断
            print("模型不可行，开始诊断...")
            model.debug = True
            model.solve(solver)
            
            # 检查哪些约束导致不可行
            for name, constraint in model.constraints.items():
                if constraint.pi < 0:  # 约束有负的对偶值，可能有问题
                    print(f"约束 {name} 可能导致不可行")
        
        return model, None

# 主函数
def main():
    # 加载数据
    S_j, land_type_mapping, region_mapping, Request_ik, Produce_ijk, Cost_ijk, Price_ik, T_j = load_data()
    
    # 构建并求解模型
    model, result_df = solve_model(S_j, land_type_mapping, region_mapping, Request_ik, Produce_ijk, Cost_ijk, Price_ik, T_j)
    
    if result_df is not None:
        # 保存结果
        result_df.to_excel("result1_1.xlsx", index=False)
        print("结果已保存至 result1_1.xlsx")
        
        # 输出摘要信息
        total_area = result_df['种植面积'].sum()
        print(f"总种植面积: {total_area:.2f}亩")
        
        # 按年份统计
        for year in sorted(result_df['年份'].unique()):
            year_df = result_df[result_df['年份'] == year]
            year_area = year_df['种植面积'].sum()
            print(f"{year}年种植面积: {year_area:.2f}亩")
        
        # 按作物统计
        crop_areas = result_df.groupby('作物')['种植面积'].sum().sort_values(ascending=False)
        print("\n作物种植面积排名:")
        print(crop_areas.head(10))
        
        # 按地块统计
        land_areas = result_df.groupby('地块')['种植面积'].sum().sort_values(ascending=False)
        print("\n地块利用排名:")
        print(land_areas.head(10))
    else:
        print("未找到可行解")

if __name__ == "__main__":
    main()