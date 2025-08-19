import pandas as pd

# 读取Excel文件中的第一个工作表
df_planting = pd.read_excel(r'D:\program8.16\data\附件2.xlsx', sheet_name='2023年的农作物种植情况')

# 处理地块区域：提取大写字母
df_planting['地块区域'] = df_planting['种植地块'].str[0].where(
    df_planting['种植地块'].notna(), 
    df_planting['种植地块'].ffill().str[0]
)

# 按作物编号、作物名称、地块区域和种植季次分组并求和
result = df_planting.groupby(['作物编号', '作物名称', '地块区域', '种植季次'])['种植面积/亩'].sum().reset_index()

# 重命名列以符合输出要求
result.columns = ['作物编号', '作物名称', '地块区域', '种植季次', '种植面积（亩）']

# 打印结果
print(result.to_string(index=False))

# 可选：保存结果到CSV文件
result.to_excel('Request.xlsx', index=False)