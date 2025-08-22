import pandas as pd
import json
from collections import defaultdict

def excel_to_json(excel_file_path, json_file_path):
    # Read Excel file
    xls = pd.ExcelFile(excel_file_path)
    
    # Initialize JSON structure
    result = {
        "regionData": {"regions": []},
        "serverData": {"servers": []},
        "riskData": {"risks": []},
        "abnormalData": {"abnormals": []},
        "relationData": {"relations": []},
        "wordCloudData": {"datas": []},
        "totalData": {},
        "mapData": {
            "voltageLevel": [],
            "colors": [],
            "categoryData": {},
            "topData": {}
        }
    }
    
    # Process each sheet
    for sheet_name in xls.sheet_names:
        df = pd.read_excel(excel_file_path, sheet_name=sheet_name)
        
        if sheet_name == "Regions":
            for _, row in df.iterrows():
                result["regionData"]["regions"].append({
                    "id": int(row["id"]),
                    "name": row["name"],
                    "value": int(row["value"])
                })
                
        elif sheet_name == "Servers":
            for _, row in df.iterrows():
                result["serverData"]["servers"].append({
                    "id": int(row["id"]),
                    "name": row["name"],
                    "value": int(row["value"])
                })
                
        elif sheet_name == "Risks":
            for _, row in df.iterrows():
                result["riskData"]["risks"].append({
                    "id": int(row["id"]),
                    "name": row["name"],
                    "value": int(row["value"])
                })
                
        elif sheet_name == "abnormalData":
            for _, row in df.iterrows():
                result["abnormalData"]["abnormals"].append({
                    "id": int(row["id"]),
                    "name": row["name"],
                    "value": float(row["value"])
                })
                
        elif sheet_name == "Relations":
            for _, row in df.iterrows():
                relation = {
                    "id": int(row["id"]),
                    "name": row["name"],
                    "speed": int(row["speed"]),
                    "value": json.loads(row["value"].replace("'", '"'))
                }
                
                if pd.notna(row["source"]):
                    relation["source"] = row["source"]
                if pd.notna(row["target"]):
                    relation["target"] = row["target"]
                    
                result["relationData"]["relations"].append(relation)
                
        elif sheet_name == "wordCloudData":
            for _, row in df.iterrows():
                result["wordCloudData"]["datas"].append({
                    "value": float(row["value"]),
                    "name": row["name"]
                })
                
        elif sheet_name == "Totals":
            result["totalData"] = df.iloc[0].to_dict()
            
        elif sheet_name == "categoryData":
            for _, row in df.iterrows():
                batch = str(row["Batch"])
                if batch not in result["mapData"]["categoryData"]:
                    result["mapData"]["categoryData"][batch] = []
                result["mapData"]["categoryData"][batch].append({
                    "name": row["Name"],
                    "value": int(row["Value"])
                })
                
        elif sheet_name == "MapTop":
            for _, row in df.iterrows():
                year = str(row["Year"])
                if year not in result["mapData"]["topData"]:
                    result["mapData"]["topData"][year] = []
                
                result["mapData"]["topData"][year].append({
                    "name": row["Name"],
                    "value": [
                        float(row["Longitude"]),
                        float(row["Latitude"]),
                        float(row["Value"])
                    ]
                })
                
        elif sheet_name == "voltageLevel":
            # voltageLevel 一般是一列，直接转为列表
            result["mapData"]["voltageLevel"] = df["voltageLevel"].astype(str).tolist()

        elif sheet_name == "colors":
            # colors 一般是一列，直接转为列表
            result["mapData"]["colors"] = df["color"].tolist()
    
    # Write to JSON file
    with open(json_file_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

# Usage example
if __name__ == "__main__":
    excel_file_path = 'code/data.xlsx'  # Replace with your Excel file path
    json_file_path = 'vue/House-price-predictor/src/api/data.json'  # Output JSON file path
    excel_to_json(excel_file_path, json_file_path)
    print(f"Excel data successfully converted to JSON file: {json_file_path}")