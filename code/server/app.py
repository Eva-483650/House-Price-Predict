# server/app.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import joblib, re, numpy as np
import pandas as pd
from fastapi import HTTPException
import traceback

app = FastAPI()

# 如果只在本机调试，精确写来源更安全
origins = [
    "http://localhost:5175",
    "http://127.0.0.1:5175",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,          # 或者 ["*"] 但不要配 allow_credentials=True
    allow_credentials=False,        # 前端没带 cookie/凭据就设 False，简单干净
    allow_methods=["*"],            # 允许所有方法
    allow_headers=["*"],            # 允许所有头
)

# 载入已训练好的模型
pipe = joblib.load('house_price_rf_model.pkl')

# ---------- 前端入参定义（尽量少而直观） ----------
class PredictIn(BaseModel):
    region: str                 = Field(..., description="区域=地区=区县")
    area: float                 = Field(..., description="面积㎡")
    rooms: int                  = Field(..., description="几室")
    halls: int                  = Field(..., description="几厅")
    floor: str | None = None    # 低层/中层/高层
    orientation: list[str] = [] # 多选：如 ['南','东南']
    yearBuilt: int | None = None
    # 可选：不在表单里的字段（给默认）
    decorate: str | None = None         # 装修
    houseType: str | None = None        # 房子类型
    followers: int | None = None        # 关注人数
    pubTime: str | None = None          # 发布时间
    lng: float | None = None            # 经度
    lat: float | None = None            # 纬度
    avgUnitPriceByDistrict: float | None = None  # 区县单价均值（可无）

# ---------- 与训练一致的列 ----------
ORIS = ['东','南','西','北','东北','东南','西北','西南']
FEATURES = (
    ["地区","户型","面积","装修","区县","经度","纬度",
     "房龄","房子类型","关注人数","楼层","发布时间","区县单价均值"]
    + [f"朝向_{o}" for o in ORIS]
)

def to_model_row(p: PredictIn) -> pd.DataFrame:
    # 1) 基础映射与默认值
    地区   = p.region or "未知"
    区县   = 地区                         # 你的数据里“地区/区县”可同名
    面积   = float(p.area) if p.area is not None else 0
      # ✅ 户型改成数值：rooms + halls
    户型   = (int(p.rooms) if p.rooms is not None else 0) + \
            (int(p.halls) if p.halls is not None else 0)
    装修   = p.decorate or "其他"
    房子类型 = p.houseType or "普通住宅"
    关注人数 = p.followers if p.followers is not None else 0
    楼层   = p.floor or "中层"
    发布时间 = p.pubTime or "一年以前发布"
    经度= float(p.lng) if p.lng is not None else 104.06   # 成都默认经度
    纬度= float(p.lat) if p.lat is not None else 30.67    # 成都默认纬度
    区县单价均值 = p.avgUnitPriceByDistrict if p.avgUnitPriceByDistrict is not None else 0

    # 2) 房龄：优先 yearBuilt 计算
    if p.yearBuilt:
        房龄 = 2025 - int(p.yearBuilt)
    else:
        房龄 = np.nan

    # 3) 朝向布尔列
    ori_set = set(p.orientation or [])
    朝向列 = {f"朝向_{o}": (1 if o in ori_set else 0) for o in ORIS}

    # 4) 组装符合训练维度的 DataFrame
    row = {
        "地区": 地区, "户型": 户型, "面积": 面积, "装修": 装修, "区县": 区县,
        "经度": 经度, "纬度": 纬度, "房龄": 房龄, "房子类型": 房子类型,
        "关注人数": 关注人数, "楼层": 楼层, "发布时间": 发布时间, "区县单价均值": 区县单价均值,
        **朝向列
    }
    # 若训练时“户型”列的取值带尾空格，请取消下一行注释以兼容
    # if row["户型"] + ' ' in YOUR_TRAIN_MAP: row["户型"] = row["户型"] + ' '
    return pd.DataFrame([row], columns=FEATURES)

@app.post("/predict")
def predict(p: PredictIn):
    try:
        X = to_model_row(p)  # 你构造特征的函数
        # 临时打印看看到底传了什么
        print("X columns:", list(X.columns))
        print("X dtypes:", X.dtypes.to_dict())
        # 如果模型可用，预测
        y = float(pipe.predict(X)[0])
        return {"price": round(y, 2), "priceRange": [round(y*0.9,2), round(y*1.1,2)], "factors": []}
    except Exception as e:
        tb = traceback.format_exc()
        print(tb)  # 打到控制台
        # 临时：把错误也返回，方便你前端知道
        raise HTTPException(status_code=500, detail=str(e))