import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import re
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.impute import SimpleImputer

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

def load_and_preprocess_data(file_path):
    """读取并预处理数据"""
    # 读取Excel数据
    df = pd.read_excel(file_path, sheet_name='Sheet1')
    return df

def train_random_forest(df, save_model=False):
    """训练随机森林模型"""
    # 定义特征和目标变量
    orientations = ['东', '南', '西', '北', '东北', '东南', '西北', '西南']
    features = [
        "地区", "户型", "面积", "装修","区县","经度", "纬度",
        "房龄", "房子类型", "关注人数", "楼层","发布时间","区县单价均值"
    ] + [f"朝向_{ori}" for ori in orientations]
    
    target = "总价"

    # 处理分类特征
    numeric_features = ["户型数值", "面积", "房龄", "关注人数", "经度", "纬度", "区县单价均值"]
    categorical_features = ["地区", "装修", "房子类型", "楼层", "发布时间", "区县"]
    bool_features        = [f"朝向_{ori}" for ori in orientations]

    # 创建预处理管道
    preprocessor = ColumnTransformer(
    transformers=[
            ('cat', Pipeline([
                ('imputer', SimpleImputer(strategy='most_frequent')),
                ('ohe', OneHotEncoder(handle_unknown='ignore'))
            ]), categorical_features),

            ('num', Pipeline([
                ('imputer', SimpleImputer(strategy='median')),
                ('scaler', StandardScaler())
            ]), numeric_features),

            ('bool', Pipeline([
                # 先把 True/False/None 变成 1/0/NaN（若已是 0/1 可去掉）
                ('imputer', SimpleImputer(strategy='constant', fill_value=0))
            ]), bool_features)
        ],
        remainder='drop'
    )
    X = df[features]
    y = df[target]

    # 划分训练集和测试集
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=42
    )

    # 创建并训练随机森林模型
    rf_model = Pipeline([
        ('preprocessor', preprocessor),
        ('regressor', RandomForestRegressor(
            n_estimators=200,
            max_depth=15,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        ))
    ])

    rf_model.fit(X_train, y_train)

    # 模型评估
    y_pred = rf_model.predict(X_test)

    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)

    print(f"模型评估结果:")
    print(f"RMSE = {rmse:.2f}")
    print(f"MAE = {mae:.2f}")
    print(f"R² = {r2:.4f}")
    
    # 可视化预测结果
    plt.figure(figsize=(10, 6))
    plt.scatter(y_test, y_pred, alpha=0.6)
    plt.plot([y.min(), y.max()], [y.min(), y.max()], 'r--', lw=2)
    plt.xlabel('实际价格 (万元)')
    plt.ylabel('预测价格 (万元)')
    plt.title('房价预测结果')
    plt.tight_layout()
    plt.savefig('prediction_results.png')
    plt.show()

    # 特征重要性分析
    feature_importances = rf_model.named_steps['regressor'].feature_importances_
    
    # 获取特征名称
    cat_features = rf_model.named_steps['preprocessor'].named_transformers_['cat'].get_feature_names_out(categorical_features)
    all_features = list(cat_features) + numeric_features + bool_features
    
    # 创建特征重要性数据框
    importance_df = pd.DataFrame({
        'feature': all_features,
        'importance': feature_importances
    }).sort_values('importance', ascending=False)
    
    print("\n特征重要性排名 (前15):")
    print(importance_df.head(15).to_string(index=False))
    
    # 可视化特征重要性
    plt.figure(figsize=(12, 8))
    top_features = importance_df.head(15)
    sns.barplot(x='importance', y='feature', data=top_features)
    plt.title('特征重要性排名 (前15)')
    plt.tight_layout()
    plt.savefig('feature_importance.png')
    plt.show()
    
    # 保存模型
    if save_model:
        joblib.dump(rf_model, 'house_price_rf_model.pkl')
        print("模型已保存为 'house_price_rf_model.pkl'")
    
    return rf_model, X_test, y_test, y_pred

def predict_new_data(model, new_data):
    """使用训练好的模型预测新数据"""
    # 确保新数据有所有需要的列
    orientations = ['东', '南', '西', '北', '东北', '东南', '西北', '西南']
    required_features = [
        "地区", "户型", "面积", "装修", "区县","经度", "纬度",
        "房龄", "房子类型", "关注人数", "楼层","发布时间","区县单价均值"
    ] + [f"朝向_{ori}" for ori in orientations]
    
    for feature in required_features:
        if feature not in new_data.columns:
            raise ValueError(f"新数据缺少必需特征: {feature}")
    
    # 进行预测
    predictions = model.predict(new_data[required_features])
    
    # 创建结果DataFrame
    result_df = new_data.copy()
    result_df['预测价格(万元)'] = predictions.round(2)
    
    return result_df

def main():
    """主函数"""
    # 加载并预处理数据
    print("正在加载和预处理数据...")
    df = load_and_preprocess_data('code/coordinates_result_with_avg_price.xlsx')
    print(f"数据加载完成，共 {len(df)} 条记录")
    
    #分离经纬度
    df[['经度', '纬度']] = df['经纬度'].str.split(',', expand=True)
    print(df['经度'].head())

    df["户型数值"] = df["户型"].str.extract(r'(\d)室(\d)厅').astype(int).sum(axis=1)

    # 训练模型
    print("\n开始训练随机森林模型...")
    model, X_test, y_test, y_pred = train_random_forest(df, save_model=True)
    
    # 示例：预测新数据
    print("\n示例预测：")
    # 从测试集中取几条数据作为示例
    sample_data = X_test.head(20).copy()
    sample_data['实际价格'] = y_test.head(20).values
    
    predictions = predict_new_data(model, sample_data)
    print(predictions[['地区', '户型', '面积', '实际价格', '预测价格(万元)']].to_string(index=False))
    
    # 保存预测结果
    predictions.to_excel('prediction_results.xlsx', index=False)
    print("\n预测结果已保存到 'prediction_results.xlsx'")

if __name__ == "__main__":
    main()