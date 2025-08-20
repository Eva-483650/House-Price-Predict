import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.metrics import mean_squared_error, r2_score
import re

# 读取Excel数据
df = pd.read_excel('result_unique_rows.xlsx', sheet_name='houses')

# 数据预处理函数
def preprocess_data(df):
    # 提取面积数值（去掉"平米"）
    df['面积'] = df['面积'].apply(lambda x: float(re.search(r'([\d.]+)', str(x)).group(1)))

    # 提取总价数值（去掉"万"）
    df['总价'] = df['总价'].apply(lambda x: float(re.search(r'([\d.]+)', str(x)).group(1)))

    # 提取单价数值（去掉逗号和"元/平"）
    df['单价'] = df['单价'].apply(lambda x: float(re.search(r'([\d,]+)', str(x)).group(1).replace(',', '')))
    
    # 提取关注人数数值
    df['关注人数'] = df['关注人数'].apply(lambda x: int(re.search(r'(\d+)', str(x)).group(1)))
    
    # 提取年份数值
    df['年份'] = df['建立时间'].apply(lambda x: int(re.search(r'(\d{4})', str(x)).group(1)))

    # 提取楼层信息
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

    # 应用到楼层列
    # 假设楼层列名为‘楼层’，如有不同请修改
    # 新增一列‘楼层分区’
    df['楼层'] = df['楼层'].apply(classify_floor)

    #提取户型信息
    df['户型'] = df['户型'].map({'1室0厅 ': 1, '2室0厅 ': 2, '3室0厅 ': 3, '1室1厅 ':2, '2室1厅 ':3,'3室1厅 ':4,'3室2厅 ':5,'4室1厅 ':5,'4室2厅 ':6})

    # 朝向分为八种，分别为：东、南、西、北、东北、东南、西北、西南
    orientations = ['东', '南', '西', '北', '东北', '东南', '西北', '西南']
    # 为每种朝向创建bool列
    for ori in orientations:
        df[f'朝向_{ori}'] = df['朝向'].astype(str).apply(lambda x: ori in x)
    return df

# 执行数据预处理
df = preprocess_data(df)

# 定义特征和目标变量
orientations = ['东', '南', '西', '北', '东北', '东南', '西北', '西南']
features = [
    "地区", "户型", "面积", "朝向_东", "朝向_南", "朝向_西", "朝向_北", "朝向_东北", "朝向_东南", "朝向_西北", "朝向_西南", "装修", 
    "年份", "房子类型", "单价", "关注人数", "楼层"
]
target = "总价"

# 处理分类特征
categorical_features = ["地区", "户型", "朝向_东", "朝向_南", "朝向_西", "朝向_北", "朝向_东北", "朝向_东南", "朝向_西北", "朝向_西南", "装修", "房子类型", "楼层"]
numeric_features = ["面积", "年份", "单价", "关注人数"]

preprocessor = ColumnTransformer(
    transformers=[
        ('cat', OneHotEncoder(handle_unknown='ignore'), categorical_features),
        ('num', 'passthrough', numeric_features)
    ])

X = df[features]
y = df[target]

# 划分训练集和测试集
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# 预处理数据
X_train_processed = preprocessor.fit_transform(X_train)
X_test_processed = preprocessor.transform(X_test)
print(type(X_train_processed))
print(type(y_train))
# 创建并训练随机森林模型
rf_model = RandomForestRegressor(
    n_estimators=200,
    max_depth=15,
    min_samples_split=5,
    min_samples_leaf=2,
    random_state=42,
    n_jobs=-1
)

rf_model.fit(X_train_processed, y_train)

# 模型评估
y_pred = rf_model.predict(X_test_processed)

rmse = np.sqrt(mean_squared_error(y_test, y_pred))
r2 = r2_score(y_test, y_pred)

print(f"模型评估结果:")
print(f"RMSE = {rmse:.2f}")
print(f"R² = {r2:.4f}")

# 特征重要性分析
feature_names = list(preprocessor.named_transformers_['cat'].get_feature_names_out(categorical_features))
feature_names += numeric_features

importances = rf_model.feature_importances_
sorted_indices = np.argsort(importances)[::-1]

print("\n特征重要性排名:")
for i in sorted_indices[:15]:  # 显示前15个重要特征
    print(f"{feature_names[i]:<40} {importances[i]:.4f}")