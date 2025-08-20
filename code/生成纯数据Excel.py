import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import re

# 加载数据
df = pd.read_excel('result_unique_rows.xlsx')
print(df.head())
print("\n数据概览:")
print(df.describe())
plt.figure(figsize=(40, 24))
# 去掉“万”并转为浮点数
df['总价'] = df['总价'].str.replace('万', '').astype(float)
df['单价'] = df['单价'].str.replace('元/平', '').str.replace(',', '').astype(float)

# 提取关注人数数值
def classify_floor(val):
    val = str(val).strip()
    if re.match(r'^[\u4e00-\u9fff]', val):
        # 直接返回中文分区
        return val[0]
    num_match = re.search(r'\d+', val)
    if num_match:
        num = int(num_match.group())
        if 1 <= num <= 5:
            return '低'
        elif 6 <= num <= 10:
            return '中'
        elif num >= 11:
            return '高'
    return np.nan

df['关注人数'] = df['关注人数'].str.extract(r'(\d+)').astype(float)
# 只保留数字和小数点，去掉所有非数字字符
df['面积'] = df['面积'].astype(str).str.extract(r'([0-9.]+)').astype(float)
df['户型'] = df['户型'].map({'1室0厅 ': 1, '1室2厅 ':3,'2室2厅 ': 4, '3室3厅 ': 6, '1室1厅 ':2, '2室1厅 ':3,'3室1厅 ':4,'2室2厅 ':4,'3室2厅 ':5,'4室0厅 ':4,'4室1厅 ':5,'4室3厅 ':7,'4室2厅 ':6,'4室4厅 ':8,'5室1厅 ':6,'5室2厅 ':7,'5室3厅 ':8,'6室1厅 ':7,'6室2厅 ':8,'7室2厅 ':9,})
# 先将无效内容替换为 NaN
df['建立时间'] = df['建立时间'].replace(['--', '暂无数据', '未知','板楼'], np.nan)
df['建立年份'] = df['建立时间'].astype(str).str.extract(r'([0-9]{4})').astype(float)
# 计算房龄（以年为单位）
df['房龄'] = 2025 - df['建立年份']
# 应用到楼层列

df['楼层'] = df['楼层'].apply(classify_floor)
# 朝向分为八种，分别为：东、南、西、北、东北、东南、西北、西南
orientations = ['东', '南', '西', '北', '东北', '东南', '西北', '西南']

# 为每种朝向创建bool列
for ori in orientations:
    df[f'朝向_{ori}'] = df['朝向'].astype(str).apply(lambda x: ori in x)
print(df[f'朝向_东'])
#发布时间替换成季度
# 发布时间预处理
import re
def classify_pub_time(val):
    val = str(val)
    # 提取“天以前发布”
    day_match = re.search(r'(\d+)天以前发布', val)
    if day_match:
        day = int(day_match.group(1))
        if 1 <= day <= 31:
            return f'{day}天以前发布'
    # 提取“个月以前发布”
    month_match = re.search(r'(\d+)个月以前发布', val)
    if month_match:
        month = int(month_match.group(1))
        if 1 <= month <= 6:
            return '一个月到半年以前发布'
        elif 7 <= month <= 12:
            return '半年到一年以前发布'
    return '一年以前发布'

# 应用分组
if '发布时间' in df.columns:
    df['发布时间'] = df['发布时间'].apply(classify_pub_time)


# 生成纯数据Excel文件
output_path = 'result_cleaned.xlsx'
df.to_excel(output_path, index=False)
print(f'已保存纯数据Excel文件：{output_path}')
