# 每隔 3 秒发送 10% 的json数据，每次递增10%
import time
import json
import os
from flask import Flask, jsonify
from flask_cors import CORS

file_path = os.path.join(os.path.dirname(__file__), "data.json")

app = Flask(__name__)
CORS(app)  # 启用CORS

# 全局变量来跟踪当前的发送位置
current_position = 0

@app.route('/api/data')
def get_data():
    global current_position
    
    try:
        # # 运行 "excel转json.py" 文件
        # os.system(f'python "{os.path.join(os.path.dirname(__file__), "excel转json.py")}"')
        
        # 重新加载数据
        with open(file_path, mode="r", encoding="utf-8") as f:
            source_json = json.load(f)
        
        # json_size = len(source_json)
        
        # # 确保至少有10条数据
        # if json_size < 10:
        #     return jsonify({"error": "数据量不足，至少需要10条数据"})
        
        # chunk_size = json_size // 10  # 10% 的数据量
        
        # # 计算当前要发送的数据范围
        # start = current_position * chunk_size
        # end = start + chunk_size
        
        # # 如果超出范围，回到开头
        # if end > json_size:
        #     end = json_size
        
        # # 获取当前片段的数据
        # res = source_json[start:end]
        
        # # 更新位置，准备下一次请求
        # current_position = (current_position + 1) % 10
        
        # print(f"发送数据范围: {start}-{end}, 数据量: {len(res)}")
        
        return source_json
    
    except Exception as e:
        print(f"发生错误: {str(e)}")
        return jsonify({"error": str(e)})

if __name__ == '__main__':
    print("启动数据服务，端口 5000")
    print("数据将每3秒发送10%的内容，依次递增")
    app.run(port=5000, debug=True)