import pandas as pd

# 读取Excel文件
df = pd.read_excel('code/coordinates_result_cleaned.xlsx', sheet_name='Sheet1')

# 计算每个区县的单价均值
district_avg_price = df.groupby('区县')['单价'].mean().reset_index()
district_avg_price.rename(columns={'单价': '区县单价均值'}, inplace=True)

# 将区县单价均值合并回原始数据框
df = df.merge(district_avg_price, on='区县', how='left')

# 保存结果到新的Excel文件
df.to_excel('code/coordinates_result_with_avg_price.xlsx', index=False)

print("处理完成！已添加'区县单价均值'列并保存到新文件。")