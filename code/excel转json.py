# 步骤 1：引入pandas库
import pandas as pd
 
# 步骤 2: 读取Excel文件
file_path = 'path_to_your_excel_file.xlsx'  # 替换为你的Excel文件路径
df = pd.read_excel(file_path)

# 步骤 3: 将DataFrame转换为JSON格式
# orient参数可以控制JSON的输出格式，例如 'records', 'index', 'columns', 'values', 'split' 等。
# 这里使用'records'格式，它会将每一行数据作为一个对象。orient='records'确保JSON输出为记录列表。
json_data = df.to_dict('records')
 
# 步骤 4: 保存JSON文件
output_file_path = 'output.json'  # 指定输出JSON文件的路径和名称
with open(output_file_path, 'w', encoding='utf-8') as f:
    f.write(json_data)
 
print("Excel数据已成功转换为JSON并保存到文件。")
