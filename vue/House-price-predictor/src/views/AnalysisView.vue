

<template>
  <div class="analysis-container text-white p-2 overflow-hidden">
    <!-- 筛选面板 -->
    <div class="bg-[rgba(30,41,59,0.6)] p-4 rounded-xl mb-4">
      <h2 class="text-lg font-semibold mb-4">筛选条件</h2>
      <br>
      <div class="filter-item">
        <span class="mb-1">区域：</span>
        <el-select 
          v-model="filters.region" 
          placeholder="请选择区域" 
          clearable
          class="w-full"
          popper-class="dark-dropdown"
        >
          <el-option 
            v-for="item in regionOptions"
            :key="item.value"
            :label="item.label"
            :value="item.value" />
        </el-select>
      </div>

      <!-- 数据结果 -->
      <div class="filter-item">
        <span class="mb-1">面积区间：</span>
        <el-slider v-model="filters.areaRange" range :min="20" :max="500" :step="10" />
        <div>{{ filters.areaRange[0] }}㎡ - {{ filters.areaRange[1] }}㎡</div>
      </div>

      <div class="filter-item">
        <span class="mb-1">价格区间：</span>
        <el-slider v-model="filters.priceRange" range :min="10" :max="1000" :step="10" />
        <div>{{ filters.priceRange[0] }}万 - {{ filters.priceRange[1] }}万</div>
      </div>

      <div class="filter-item">
        <span class="mb-1">户型：</span>
        <el-checkbox-group v-model="filters.houseTypes">
          <el-checkbox 
            v-for="item in houseTypeOptions" 
            :key="item.value" 
            :label="item.value"
            class="text-white"
          >
            {{ item.label }}
          </el-checkbox>
        </el-checkbox-group>
      </div>
    </div>

    <!-- 数据展示区域 -->
    <div class="bg-[rgba(30,41,59,0.6)] p-4 rounded-xl flex-1">
      <h2 class="text-lg font-semibold mb-4">数据结果</h2>
      <el-skeleton v-if="loading" rows="5" animated />
      <div v-else>
        <pre>{{ analysisData }}</pre>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from "vue";

// 筛选条件
const filters = ref({
  region: "", // 区域
  areaRange: [50, 200], // 面积区间
  priceRange: [50, 500], // 价格区间 (单位: 万)
  houseTypes: [] // 户型
});

// 数据展示
const analysisData = ref(null);
const loading = ref(false);

// 模拟区域和户型数据
const regionOptions = [
  { label: "全部", value: "" },
  { label: "天河区", value: "天河区" },
  { label: "海珠区", value: "海珠区" },
  { label: "越秀区", value: "越秀区" }
];

const houseTypeOptions = [
  { label: "一居室", value: "1室" },
  { label: "二居室", value: "2室" },
  { label: "三居室", value: "3室" },
  { label: "四居室", value: "4室" }
];

// 获取数据的方法 需要重写2
const fetchAnalysisData = async () => {
  try {
    loading.value = true;
    const { data } = await axios.get("/api/analysis_data", {
      params: filters.value
    });
    analysisData.value = data;
  } catch (err) {
    ElMessage.error("获取数据失败");
  } finally {
    loading.value = false;
  }
};

// 监听筛选器变化，自动请求数据
watch(filters, fetchAnalysisData, { deep: true });

// 初始化时获取一次
fetchAnalysisData();
</script>

<style scoped>
.analysis-container {
  display: flex;
  flex-direction:row;
  height: 100%;
}

.filter-item {
  margin-bottom: 16px;
  display: flex;
  flex-direction: column;
}

/* 让下拉框菜单也适配暗色 */
:deep(.dark-dropdown) {
  background-color: rgba(30,41,59,0.9);
  color: #fff;
}
</style>
