<template>
  <div class="map-container">
    <div class="map-tip">
      <p>缩放地图 → 查看不同层级</p>
      <p>点击标注 → 查看房源信息和详细位置</p>
    </div>
    <button class="logout-btn" @click="handleLogout">退出</button>
    <div id="map" class="map"></div>
  </div>
</template>

<script setup>
import { onMounted } from "vue";
import { useRouter } from "vue-router"; // 导入 useRouter
import { loadBMapGL } from "../utils/loadBMapGL";

// 房源数据示例
const points = [
  {
    title: "锦江区房源",
    content: "价格: 500万<br>面积: 120㎡",
    lng: 104.0713,
    lat: 30.5728,
  },
  {
    title: "武侯区房源",
    content: "价格: 430万<br>面积: 98㎡",
    lng: 104.0606,
    lat: 30.5626,
  },
  {
    title: "成华区房源",
    content: "价格: 380万<br>面积: 110㎡",
    lng: 104.0928,
    lat: 30.5803,
  },
];

// 获取路由实例
const router = useRouter();

// 定义退出方法
const handleLogout = () => {
  // 这里可以添加清除用户登录状态的逻辑，例如：
  // localStorage.removeItem("userToken");
  // sessionStorage.clear();

  // 使用 Vue Router 跳转到登录页面或其他指定页面
  // 假设您的登录路由名称为 'Login'
  router.push({ name: 'Home' });
};

onMounted(async () => {
  const BMapGL = await loadBMapGL("1HCjQtCG2rxE32RvMZkAB4hSW3bAfZGR");

  const map = new BMapGL.Map("map", { tilt: 45 });
  const center = new BMapGL.Point(104.0668, 30.5728);
  map.centerAndZoom(center, 12);
  map.enableScrollWheelZoom(true);
  map.enableContinuousZoom(true);
  map.setTilt(45);
  map.setHeading(0);

  const geocoder = new BMapGL.Geocoder();

  points.forEach((p) => {
    const marker = new BMapGL.Marker(new BMapGL.Point(p.lng, p.lat));
    map.addOverlay(marker);

    marker.addEventListener("click", () => {
      geocoder.getLocation(new BMapGL.Point(p.lng, p.lat), (result) => {
        const address = result.address || "未获取到详细地址";
        const infoContent = `
          <div class="info-card">
            <h4>${p.title}</h4>
            <p>${p.content}</p>
            <p>详细地址: ${address}</p>
          </div>
        `;
        const infoWindow = new BMapGL.InfoWindow(infoContent, {
          width: 300,
          height: 250,
          offset: new BMapGL.Size(0, -30),
        });
        map.openInfoWindow(infoWindow, new BMapGL.Point(p.lng, p.lat));
      });
    });
  });
});
</script>

<style scoped>
.map-container {
  width: 100%;
  height: 100vh;
  position: relative;
}
.map {
  width: 100%;
  height: 100%;
}

.map-tip {
  position: absolute;
  top: 10px;
  left: 10px;
  background-color: rgba(30, 41, 59, 0.7);
  color: white;
  padding: 10px;
  border-radius: 6px;
  font-size: 14px;
  z-index: 10;
}

/* 新增的退出按钮样式 */
.logout-btn {
  position: absolute;
  top: 10px;
  right: 10px;
  padding: 8px 16px;
  background-color: #dc3545; /* 红色背景 */
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  z-index: 10;
  transition: background-color 0.3s ease;
}
.logout-btn:hover {
  background-color: #c82333;
}

/* 信息卡片样式 */
.info-card {
  width: 100%;
  font-family: "Arial", sans-serif;
}
.info-card h4 {
  margin: 0 0 4px 0;
  font-size: 16px;
  color: #333;
}
.info-card p {
  margin: 2px 0;
  font-size: 14px;
  color: #555;
}
</style>