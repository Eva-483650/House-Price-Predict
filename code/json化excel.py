import json
import pandas as pd
from collections.abc import MutableMapping

def flatten_dict(d, parent_key='', sep='_'):
    """
    Flatten nested dictionary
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
    # Read JSON file
    with open(json_file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Create ExcelWriter object
    with pd.ExcelWriter(excel_file_path, engine='xlsxwriter') as writer:
        # Process regionData
        region_df = pd.DataFrame(data['regionData']['regions'])
        region_df.to_excel(writer, sheet_name='Regions', index=False)
        
        # Process serverData
        server_df = pd.DataFrame(data['serverData']['servers'])
        server_df.to_excel(writer, sheet_name='Servers', index=False)
        
        # Process riskData
        risk_df = pd.DataFrame(data['riskData']['risks'])
        risk_df.to_excel(writer, sheet_name='Risks', index=False)
        
        # Process abnormalData
        abnormal_df = pd.DataFrame(data['abnormalData']['abnormals'])
        abnormal_df.to_excel(writer, sheet_name='Abnormals', index=False)
        
        # Process relationData
        relation_df = pd.DataFrame(data['relationData']['relations'])
        relation_df.to_excel(writer, sheet_name='Relations', index=False)
        
        # Process wordCloudData
        wordcloud_df = pd.DataFrame(data['wordCloudData']['datas'])
        wordcloud_df.to_excel(writer, sheet_name='WordCloud', index=False)
        
        # Process totalData
        total_df = pd.DataFrame([flatten_dict(data['totalData'])])
        total_df.to_excel(writer, sheet_name='Totals', index=False)
        
        # Process mapData - categoryData
        category_data = data['mapData']['categoryData']
        map_category_rows = []
        for year, provinces in category_data.items():
            for province in provinces:
                map_category_rows.append({
                    'Year': year,
                    'Province': province['name'],
                    'Value': province['value']
                })
        map_category_df = pd.DataFrame(map_category_rows)
        map_category_df.to_excel(writer, sheet_name='MapCategory', index=False)
        
        # Process mapData - topData
        top_data = data['mapData']['topData']
        map_top_rows = []
        for year, cities in top_data.items():
            for city in cities:
                map_top_rows.append({
                    'Year': year,
                    'City': city['name'],
                    'Longitude': city['value'][0],
                    'Latitude': city['value'][1],
                    'Value': city['value'][2]
                })
        map_top_df = pd.DataFrame(map_top_rows)
        map_top_df.to_excel(writer, sheet_name='MapTop', index=False)
        
        # Process mapData - voltageLevel and colors
        map_meta_df = pd.DataFrame({
            'VoltageLevel': data['mapData']['voltageLevel'],
            'Colors': data['mapData']['colors'][:len(data['mapData']['voltageLevel'])]
        })
        map_meta_df.to_excel(writer, sheet_name='MapMeta', index=False)

# Usage example
if __name__ == "__main__":
    json_file_path = r'd:\program8.19\code\template.json'  # Replace with your JSON file path
    excel_file_path = 'data.xlsx'  # Output Excel file path
    json_to_excel(json_file_path, excel_file_path)
    print(f"JSON data successfully converted to Excel file: {excel_file_path}")