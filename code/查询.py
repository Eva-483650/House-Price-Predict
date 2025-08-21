from flask import Flask, request, jsonify
import json
from datetime import datetime

app = Flask(__name__)

# 模拟数据库中的房源数据
# 实际应用中应替换为数据库查询操作
mock_house_data = [
    {
        "id": 1,
        "region": "天河区",
        "area": 89,
        "price": 320,
        "rooms": 3,
        "halls": 2,
        "floor": "中层",
        "orientation": "南北",
        "year_built": 2010,
    },
    {
        "id": 2,
        "region": "海珠区",
        "area": 65,
        "price": 210,
        "rooms": 2,
        "halls": 1,
        "floor": "低层",
        "orientation": "南",
        "year_built": 2005,
    },
    {
        "id": 3,
        "region": "越秀区",
        "area": 120,
        "price": 480,
        "rooms": 4,
        "halls": 2,
        "floor": "高层",
        "orientation": "东",
        "year_built": 2015,
    },
    {
        "id": 4,
        "region": "天河区",
        "area": 78,
        "price": 290,
        "rooms": 3,
        "halls": 1,
        "floor": "中层",
        "orientation": "南北",
        "year_built": 2008,
    },
]


@app.route("/api/analysis_data")
def get_analysis_data():
    try:
        # 获取前端传递的筛选参数
        region = request.args.get("region", "")
        area_min = float(request.args.get("areaRange[0]", 20))
        area_max = float(request.args.get("areaRange[1]", 500))
        price_min = float(request.args.get("priceRange[0]", 10))
        price_max = float(request.args.get("priceRange[1]", 1000))
        rooms = int(request.args.get("rooms", 0)) if request.args.get("rooms") else None
        halls = int(request.args.get("halls", 0)) if request.args.get("halls") else None

        # 筛选数据
        filtered_data = []
        for house in mock_house_data:
            # 区域筛选
            if region and house["region"] != region:
                continue

            # 面积筛选
            if not (area_min <= house["area"] <= area_max):
                continue

            # 价格筛选
            if not (price_min <= house["price"] <= price_max):
                continue

            # 户型筛选
            if rooms is not None and house["rooms"] != rooms:
                continue
            if halls is not None and house["halls"] != halls:
                continue

            filtered_data.append(house)

        # 生成分析结果
        analysis_result = {
            "total_count": len(filtered_data),
            "region_distribution": {},
            "average_price": 0,
            "average_area": 0,
            "data_list": filtered_data,
        }

        # 计算区域分布
        for house in filtered_data:
            region = house["region"]
            if region in analysis_result["region_distribution"]:
                analysis_result["region_distribution"][region] += 1
            else:
                analysis_result["region_distribution"][region] = 1

        # 计算平均价格和面积
        if filtered_data:
            total_price = sum(house["price"] for house in filtered_data)
            total_area = sum(house["area"] for house in filtered_data)
            analysis_result["average_price"] = round(
                total_price / len(filtered_data), 2
            )
            analysis_result["average_area"] = round(total_area / len(filtered_data), 2)

        # 添加查询时间
        analysis_result["query_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        res = jsonify(analysis_result)
        print(res)
        return res

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
