import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from pandas.plotting import parallel_coordinates
import re

# 设置中文显示和样式
plt.rcParams['font.sans-serif'] = ['SimHei']  # 黑体
plt.rcParams['axes.unicode_minus'] = False 

# 加载数据
df = pd.read_excel('result_unique_rows.xlsx')
print(df.head())
print("\n数据概览:")
print(df.describe())
plt.figure(figsize=(40, 24))
# 去掉“万”并转为浮点数
df['总价数值'] = df['总价'].str.replace('万', '').astype(float)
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

df['关注人数数值'] = df['关注人数'].str.extract(r'(\d+)').astype(float)
# 只保留数字和小数点，去掉所有非数字字符
df['面积数值'] = df['面积'].astype(str).str.extract(r'([0-9.]+)').astype(float)
df['户型数值'] = df['户型'].map({'1室0厅 ': 1, '1室2厅 ':3,'2室2厅 ': 4, '3室3厅 ': 6, '1室1厅 ':2, '2室1厅 ':3,'3室1厅 ':4,'2室2厅 ':4,'3室2厅 ':5,'4室0厅 ':4,'4室1厅 ':5,'4室3厅 ':7,'4室2厅 ':6,'4室4厅 ':8,'5室1厅 ':6,'5室2厅 ':7,'5室3厅 ':8,'6室1厅 ':7,'6室2厅 ':8,'7室2厅 ':9,})
# 先将无效内容替换为 NaN
df['建立时间'] = df['建立时间'].replace(['--', '暂无数据', '未知','板楼'], np.nan)
df['建立年份'] = df['建立时间'].astype(str).str.extract(r'([0-9]{4})').astype(float)
# 计算房龄（以年为单位）
df['房龄'] = 2025 - df['建立年份']
# 应用到楼层列
# 假设楼层列名为‘楼层’，如有不同请修改
# 新增一列‘楼层分区’
df['楼层分区'] = df['楼层'].apply(classify_floor)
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


# 修改后的代码 - 将x变量同时赋给hue，并设置legend=False
sns.boxplot(x='地区', y='总价数值', data=df, hue='地区', 
            palette='Set2', legend=False)
plt.title('各区域二手房价格分布对比', fontsize=15)
plt.xlabel('区域', fontsize=12)
plt.ylabel('价格(万元)', fontsize=12)
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()


plt.figure(figsize=(12, 6))
sns.histplot(df['总价数值'], kde=True, bins=15, color='royalblue')
plt.title('二手房价格分布直方图', fontsize=15)
plt.xlabel('价格(万元)', fontsize=12)
plt.ylabel('频数', fontsize=12)
plt.axvline(df['总价数值'].mean(), color='red', linestyle='--', label=f'均值: {df["总价数值"].mean():.1f}万')
plt.legend()
plt.tight_layout()
plt.show()


district_price = df.groupby('地区')['总价数值'].mean().sort_values(ascending=False)

plt.figure(figsize=(20, 12))
sns.heatmap(district_price.to_frame(), annot=True, fmt=".0f", cmap='YlOrRd', 
            cbar_kws={'label': '平均价格(万元)'})
plt.title('各区域二手房平均价格热力图', fontsize=15)
plt.xlabel('价格', fontsize=12)
plt.ylabel('区域', fontsize=12)
plt.tight_layout()
plt.show()


plt.figure(figsize=(12, 8))
scatter = sns.scatterplot(x='面积数值', y='总价数值', size='户型数值', hue='地区',
                         sizes=(50, 200), alpha=0.7, data=df, palette='viridis')

plt.title('面积-价格-卧室数量关系气泡图', fontsize=15)
plt.xlabel('面积(㎡)', fontsize=12)
plt.ylabel('价格(万元)', fontsize=12)
plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')

# 添加回归线
sns.regplot(x='面积数值', y='总价数值', data=df, scatter=False, color='red', line_kws={'linestyle':'--'})

plt.tight_layout()
plt.show()



plt.figure(figsize=(12, 6))
sns.regplot(x='房龄', y='总价数值', data=df, scatter_kws={'alpha':0.6}, 
           line_kws={'color':'red'}, ci=95)

plt.title('房龄对价格的影响分析', fontsize=15)
plt.xlabel('房龄(年)', fontsize=12)
plt.ylabel('价格(万元)', fontsize=12)

# 计算并显示相关系数
corr = df[['房龄', '总价数值']].corr().iloc[0,1]
plt.text(0.95, 0.95, f'相关系数: {corr:.2f}', 
         transform=plt.gca().transAxes, ha='right')

plt.tight_layout()
plt.show()






plt.figure(figsize=(10, 6))
sns.barplot(x='楼层分区', y='总价数值', hue='地区', 
            data=df, errorbar=None, palette='Set3')
plt.title('不同楼层位置的区域价格对比', fontsize=15)
plt.xlabel('楼层位置', fontsize=12)
plt.ylabel('平均价格(万元)', fontsize=12)
plt.legend(title='区域')
plt.tight_layout()
plt.show()


plt.figure(figsize=(14, 8))
print(df['地区'])
parallel_coordinates(df[['地区', '面积数值', '总价数值', '户型数值', '房龄']], 
                        '地区',colormap='viridis', alpha=0.6)
plt.title('二手房多维度平行坐标分析', fontsize=15)
plt.xlabel('特征', fontsize=12)
plt.ylabel('数值', fontsize=12)
plt.xticks(rotation=45)
plt.grid(True, linestyle='--', alpha=0.6)
plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
plt.tight_layout()
plt.show()


from mpl_toolkits.mplot3d import Axes3D

fig = plt.figure(figsize=(14, 10))
ax = fig.add_subplot(111, projection='3d')

scatter = ax.scatter(df['面积数值'], df['总价数值'], df['房龄'], 
                    c=df['总价数值'], cmap='viridis', s=50)

ax.set_title('面积-价格-房龄3D关系图', fontsize=15)
ax.set_xlabel('面积(㎡)', fontsize=12)
ax.set_ylabel('价格(万元)', fontsize=12)
ax.set_zlabel('房龄(年)', fontsize=12)

# 添加颜色条
cbar = fig.colorbar(scatter, pad=0.1)
cbar.set_label('价格(万元)', rotation=270, labelpad=15)

plt.tight_layout()
plt.show()



# 相关性分析：每种朝向与房价的相关性
corrs = {}
for ori in orientations:
    corrs[ori] = df[[f'朝向_{ori}', '总价数值']].corr().iloc[0,1]

# 输出相关性结果
print('各朝向与房价的相关性：')
for ori in orientations:
    print(f'{ori}: {corrs[ori]:.3f}')

# 可视化
plt.figure(figsize=(8, 5))
plt.bar(corrs.keys(), corrs.values(), color='skyblue')
plt.title('各朝向与房价的相关性')
plt.xlabel('朝向')
plt.ylabel('相关系数')
plt.tight_layout()
plt.show()