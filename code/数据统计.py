import pandas as pd
import matplotlib.pyplot as plt
# 修复中文显示问题
plt.rcParams['font.sans-serif'] = ['Fangsong', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False
import seaborn as sns
import numpy as np
from pandas.plotting import parallel_coordinates
import re
from datetime import datetime

# 设置中文显示和样式
plt.rcParams['font.sans-serif'] = ['SimHei']  # 黑体
plt.rcParams['axes.unicode_minus'] = False
sns.set_style("whitegrid")

# 加载数据
df = pd.read_excel('result_unique_rows.xlsx')

print("数据基本信息:")
print(f"数据集形状: {df.shape}")
print("\n前5条数据:")
print(df.head())

print("\n数据概览:")
print(df.describe())

print("\n缺失值情况:")
print(df.isnull().sum())

# 数据清洗和预处理
# 提取面积数值
df['面积数值'] = df['面积'].str.extract('(\d+\.?\d*)').astype(float)

# 提取单价数值（去除逗号并转换为数值）
df['单价数值'] = df['单价'].str.replace(',', '').str.extract('(\d+)').astype(float)

# 提取总价数值
df['总价数值'] = df['总价'].str.extract('(\d+\.?\d*)').astype(float)

# 提取关注人数数值
df['关注人数数值'] = df['关注人数'].str.extract('(\d+)').astype(float)

# 提取楼层信息
df['楼层类型'] = df['楼层'].apply(lambda x: '低楼层' if '低' in x else ('中楼层' if '中' in x else ('高楼层' if '高' in x else '未知')))

# 分析不同地区的房价分布
plt.figure(figsize=(14, 8))
area_price = df.groupby('地区')['单价数值'].mean().sort_values(ascending=False)
sns.barplot(x=area_price.values, y=area_price.index)
plt.title('不同地区平均单价对比')
plt.xlabel('平均单价(元/平)')
plt.tight_layout()
plt.savefig('地区单价对比.png', dpi=300, bbox_inches='tight')
plt.show()

# 户型分布分析
plt.figure(figsize=(12, 6))
room_type_count = df['户型'].value_counts()
sns.barplot(x=room_type_count.values, y=room_type_count.index)
plt.title('户型分布')
plt.xlabel('数量')
plt.tight_layout()
plt.savefig('户型分布.png', dpi=300, bbox_inches='tight')
plt.show()

# 面积与单价的关系
plt.figure(figsize=(10, 6))
sns.scatterplot(x='面积数值', y='单价数值', data=df, alpha=0.6)
plt.title('面积与单价关系')
plt.xlabel('面积(平米)')
plt.ylabel('单价(元/平)')
plt.tight_layout()
plt.savefig('面积单价关系.png', dpi=300, bbox_inches='tight')
plt.show()

# 装修情况分析
plt.figure(figsize=(10, 6))
decoration_count = df['装修'].value_counts()
plt.pie(decoration_count.values, labels=decoration_count.index, autopct='%1.1f%%')
plt.title('装修情况分布')
plt.tight_layout()
plt.savefig('装修情况分布.png', dpi=300, bbox_inches='tight')
plt.show()

# 朝向分析
plt.figure(figsize=(12, 6))
orientation_count = df['朝向'].value_counts()
sns.barplot(x=orientation_count.values, y=orientation_count.index)
plt.title('朝向分布')
plt.xlabel('数量')
plt.tight_layout()
plt.savefig('朝向分布.png', dpi=300, bbox_inches='tight')
plt.show()

# 楼层类型与单价的关系
plt.figure(figsize=(10, 6))
sns.boxplot(x='楼层类型', y='单价数值', data=df)
plt.title('不同楼层类型单价对比')
plt.xlabel('楼层类型')
plt.ylabel('单价(元/平)')
plt.tight_layout()
plt.savefig('楼层单价对比.png', dpi=300, bbox_inches='tight')
plt.show()


# 房价区间分布
plt.figure(figsize=(12, 6))
price_bins = [0, 10000, 15000, 20000, 25000, 30000, 50000]
price_labels = ['<1万', '1-1.5万', '1.5-2万', '2-2.5万', '2.5-3万', '>3万']
df['价格区间'] = pd.cut(df['单价数值'], bins=price_bins, labels=price_labels)
price_interval_count = df['价格区间'].value_counts().sort_index()
sns.barplot(x=price_interval_count.index, y=price_interval_count.values)
plt.title('房价区间分布')
plt.xlabel('价格区间(元/平)')
plt.ylabel('数量')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('房价区间分布.png', dpi=300, bbox_inches='tight')
plt.show()

# 面积区间分布
plt.figure(figsize=(12, 6))
area_bins = [0, 50, 70, 90, 110, 130, 150, 200, 300]
area_labels = ['<50', '50-70', '70-90', '90-110', '110-130', '130-150', '150-200', '>200']
df['面积区间'] = pd.cut(df['面积数值'], bins=area_bins, labels=area_labels)
area_interval_count = df['面积区间'].value_counts().sort_index()
sns.barplot(x=area_interval_count.index, y=area_interval_count.values)
plt.title('面积区间分布')
plt.xlabel('面积区间(平米)')
plt.ylabel('数量')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('面积区间分布.png', dpi=300, bbox_inches='tight')
plt.show()

# 建立时间分析
plt.figure(figsize=(12, 6))
year_count = df['建立时间'].value_counts().sort_index()
sns.barplot(x=year_count.index, y=year_count.values)
plt.title('房屋建立时间分布')
plt.xlabel('建立年份')
plt.ylabel('数量')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('建立时间分布.png', dpi=300, bbox_inches='tight')
plt.show()

# 相关性热力图
numeric_cols = ['面积数值', '单价数值', '总价数值', '关注人数数值']
correlation_matrix = df[numeric_cols].corr()

plt.figure(figsize=(10, 8))
sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0)
plt.title('变量相关性热力图')
plt.tight_layout()
plt.savefig('相关性热力图.png', dpi=300, bbox_inches='tight')
plt.show()

# 高级分析：不同户型的单价对比
plt.figure(figsize=(14, 8))
# 选取数量较多的户型
top_room_types = df['户型'].value_counts().head(5).index
filtered_df = df[df['户型'].isin(top_room_types)]
sns.boxplot(x='户型', y='单价数值', data=filtered_df)
plt.title('不同户型单价对比')
plt.xlabel('户型')
plt.ylabel('单价(元/平)')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('不同户型单价对比.png', dpi=300, bbox_inches='tight')
plt.show()

# 保存处理后的数据
df.to_csv('processed_real_estate_data.csv', index=False, encoding='utf-8-sig')

print("\n高级统计分析:")
print("="*50)

# 价格统计分析
print("\n1. 价格统计分析:")
print(f"平均单价: {df['单价数值'].mean():.2f} 元/平")
print(f"单价中位数: {df['单价数值'].median():.2f} 元/平")
print(f"最高单价: {df['单价数值'].max():.2f} 元/平")
print(f"最低单价: {df['单价数值'].min():.2f} 元/平")
print(f"单价标准差: {df['单价数值'].std():.2f} 元/平")

# 面积统计分析
print("\n2. 面积统计分析:")
print(f"平均面积: {df['面积数值'].mean():.2f} 平米")
print(f"面积中位数: {df['面积数值'].median():.2f} 平米")
print(f"最大面积: {df['面积数值'].max():.2f} 平米")
print(f"最小面积: {df['面积数值'].min():.2f} 平米")

# 地区价格排名
print("\n3. 地区价格排名(前10):")
top_areas = df.groupby('地区')['单价数值'].mean().sort_values(ascending=False).head(10)
for i, (area, price) in enumerate(top_areas.items(), 1):
    print(f"{i}. {area}: {price:.2f} 元/平")

# 关注度分析
print("\n4. 关注度分析:")
print(f"平均关注人数: {df['关注人数数值'].mean():.1f}")
print(f"最高关注人数: {df['关注人数数值'].max():.0f}")
print(f"关注人数为0的房源数量: {(df['关注人数数值'] == 0).sum()}")


print("\n所有可视化图表已保存为PNG文件")
print("处理后的数据已保存为 'processed_real_estate_data.csv'")