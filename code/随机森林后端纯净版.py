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
    categorical_features = ["地区", "装修", "房子类型", "楼层","发布时间","区县"]
    numeric_features = ["户型", "面积", "房龄", "关注人数","经度", "纬度","区县单价均值"]
    bool_features = [f"朝向_{ori}" for ori in orientations]

    # 创建预处理管道
    preprocessor = ColumnTransformer(
        transformers=[
            ('cat', OneHotEncoder(handle_unknown='ignore'), categorical_features),
            ('num', StandardScaler(), numeric_features),
            ('bool', 'passthrough', bool_features)
        ])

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

# 在文件末尾添加以下代码

def interactive_prediction(model):
    """交互式房价预测函数"""
    print("\n=== 房价预测系统 ===")
    print("请输入以下房屋信息进行价格预测：")
    
    # 收集用户输入
    data = {}
    
    # 基本信息
    data['地区'] = input("地区: ")
    data['区县'] = input("区县: ")
    data['户型'] = float(input("户型(室): "))
    data['面积'] = float(input("面积(平方米): "))
    data['装修'] = input("装修(精装/简装/毛坯): ")
    data['房子类型'] = input("房子类型(普通住宅/公寓/别墅等): ")
    data['房龄'] = int(input("房龄(年): "))
    data['楼层'] = input("楼层(高/中/低): ")
    data['关注人数'] = int(input("关注人数: "))
    data['发布时间'] = input("发布时间(如2023-01): ")
    
    # 经纬度信息
    data['经度'] = float(input("经度: "))
    data['纬度'] = float(input("纬度: "))
    data['区县单价均值'] = float(input("区县单价均值: "))
    
    # 朝向信息
    print("\n请选择朝向(可多选，输入多个数字以空格分隔):")
    print("1.东 2.南 3.西 4.北 5.东北 6.东南 7.西北 8.西南")
    orientations_input = input("选择: ").split()
    
    # 初始化所有朝向为0
    orientations = ['东', '南', '西', '北', '东北', '东南', '西北', '西南']
    for ori in orientations:
        data[f"朝向_{ori}"] = 0
    
    # 设置用户选择的朝向为1
    for choice in orientations_input:
        if choice.isdigit() and 1 <= int(choice) <= 8:
            ori = orientations[int(choice)-1]
            data[f"朝向_{ori}"] = 1
    
    # 创建DataFrame
    input_df = pd.DataFrame([data])
    
    # 进行预测
    prediction = model.predict(input_df)[0]
    
    print(f"\n预测结果: 房屋总价约为 {prediction:.2f} 万元")
    print(f"折合单价约为 {prediction/data['面积']:.2f} 万元/平方米")
    
    return prediction

# 修改main函数，添加交互式预测选项
def main():
    """主函数"""
    # 加载并预处理数据
    print("正在加载和预处理数据...")
    df = load_and_preprocess_data('code/coordinates_result_with_avg_price.xlsx')
    print(f"数据加载完成，共 {len(df)} 条记录")
    
    # 分离经纬度
    df[['经度', '纬度']] = df['经纬度'].str.split(',', expand=True)
    df['经度'] = df['经度'].astype(float)
    df['纬度'] = df['纬度'].astype(float)
    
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
    
    # 添加交互式预测
    while True:
        try:
            response = input("\n是否进行交互式预测? (y/n): ").lower()
            if response == 'y':
                interactive_prediction(model)
            elif response == 'n':
                print("感谢使用房价预测系统!")
                break
            else:
                print("请输入 y 或 n")
        except Exception as e:
            print(f"预测过程中出现错误: {e}")
            print("请重新输入正确的数据格式")

if __name__ == "__main__":
    main()