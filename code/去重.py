import pandas as pd

# 读取Excel文件
file_path = 'result.xlsx'  # 替换为实际文件路径
df = pd.read_excel(file_path, sheet_name='houses')

print(f"原始数据行数: {len(df)}")

# 去除完全重复的行（所有列值都相同）
unique_rows = df.drop_duplicates()

print(f"去重后唯一行数: {len(unique_rows)}")
print(f"移除了 {len(df) - len(unique_rows)} 个重复行")

# 保存唯一行到新Excel文件
output_file = "result_unique_rows.xlsx"
unique_rows.to_excel(output_file, index=False, sheet_name='houses')
print(f"唯一行已保存到: {output_file}")