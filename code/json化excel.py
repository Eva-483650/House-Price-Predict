import json
import pandas as pd
from collections.abc import MutableMapping

def flatten_dict(d, parent_key='', sep='_'):
    """
    展平嵌套字典
    """
    items = []
    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        if isinstance(v, MutableMapping):
            items.extend(flatten_dict(v, new_key, sep=sep).items())
        else:
            items.append((new_key, v))
    return dict(items)

def json_to_excel(json_file_path, excel_file_path):
    # 读取JSON文件
    with open(json_file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # 创建ExcelWriter对象
    with pd.ExcelWriter(excel_file_path, engine='xlsxwriter') as writer:
        # 处理regionData
        region_df = pd.DataFrame(data['regionData']['regions'])
        region_df.to_excel(writer, sheet_name='区域数据', index=False)
        
        # 处理serverData
        server_df = pd.DataFrame(data['serverData']['servers'])
        server_df.to_excel(writer, sheet_name='服务数据', index=False)
        
        # 处理riskData
        risk_df = pd.DataFrame(data['riskData']['risks'])
        risk_df.to_excel(writer, sheet_name='风险数据', index=False)
        
        # 处理abnormalData
        abnormal_df = pd.DataFrame(data['abnormalData']['abnormals'])
        abnormal_df.to_excel(writer, sheet_name='异常数据', index=False)
        
        # 处理relationData
        relation_df = pd.DataFrame(data['relationData']['relations'])
        relation_df.to_excel(writer, sheet_name='关系数据', index=False)
        
        # 处理wordCloudData
        wordcloud_df = pd.DataFrame(data['wordCloudData']['datas'])
        wordcloud_df.to_excel(writer, sheet_name='词云数据', index=False)
        
        # 处理totalData
        total_df = pd.DataFrame([flatten_dict(data['totalData'])])
        total_df.to_excel(writer, sheet_name='总计数据', index=False)
        
        # 处理mapData - categoryData
        category_data = data['mapData']['categoryData']
        map_category_rows = []
        for year, provinces in category_data.items():
            for province in provinces:
                map_category_rows.append({
                    '年份': year,
                    '省份': province['name'],
                    '值': province['value']
                })
        map_category_df = pd.DataFrame(map_category_rows)
        map_category_df.to_excel(writer, sheet_name='地图分类数据', index=False)
        
        # 处理mapData - topData
        top_data = data['mapData']['topData']
        map_top_rows = []
        for year, cities in top_data.items():
            for city in cities:
                map_top_rows.append({
                    '年份': year,
                    '城市': city['name'],
                    '经度': city['value'][0],
                    '纬度': city['value'][1],
                    '值': city['value'][2]
                })
        map_top_df = pd.DataFrame(map_top_rows)
        map_top_df.to_excel(writer, sheet_name='地图Top数据', index=False)
        
        # 处理mapData - voltageLevel和colors
        map_meta_df = pd.DataFrame({
            '电压等级': data['mapData']['voltageLevel'],
            '颜色': data['mapData']['colors'][:len(data['mapData']['voltageLevel'])]
        })
        map_meta_df.to_excel(writer, sheet_name='地图元数据', index=False)

# 使用示例
if __name__ == "__main__":
    json_file_path = r'd:\program8.19\code\template.json'  # 替换为你的JSON文件路径
    excel_file_path = 'template.xlsx'  # 输出的Excel文件路径
    json_to_excel(json_file_path, excel_file_path)
    print(f"JSON数据已成功转换为Excel文件: {excel_file_path}")