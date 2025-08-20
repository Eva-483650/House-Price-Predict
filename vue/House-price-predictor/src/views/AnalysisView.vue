
<template>
  <div class="analysis-container">
    <!-- 筛选面板 -->
    <el-card class="filter-panel">
      <template #header>筛选条件</template>
      
      <div class="filter-item">
        <span>区域：</span>
        <el-select v-model="filters.region" placeholder="请选择区域" clearable>
          <el-option 
            v-for="item in regionOptions"
            :key="item.value"
            :label="item.label"
            :value="item.value" />
        </el-select>
      </div>

      <div class="filter-item">
        <span>面积区间：</span>
        <el-slider v-model="filters.areaRange" range :min="20" :max="500" :step="10" />
        <span>{{ filters.areaRange[0] }}㎡ - {{ filters.areaRange[1] }}㎡</span>
      </div>

      <div class="filter-item">
        <span>价格区间：</span>
        <el-slider v-model="filters.priceRange" range :min="10" :max="1000" :step="10" />
        <span>{{ filters.priceRange[0] }}万 - {{ filters.priceRange[1] }}万</span>
      </div>

      <div class="filter-item">
        <span>户型：</span>
        <el-checkbox-group v-model="filters.houseTypes">
          <el-checkbox v-for="item in houseTypeOptions" :key="item.value" :label="item.value">
            {{ item.label }}
          </el-checkbox>
        </el-checkbox-group>
      </div>
    </el-card>

    <!-- 数据展示区域 -->
    <el-card class="result-panel">
      <template #header>数据结果</template>
      <el-skeleton v-if="loading" rows="5" animated />
      <div v-else>
        <pre>{{ analysisData }}</pre>
      </div>
    </el-card>
  </div>
</template>



<script setup>
import PageContainer from '@/views/components/PageContainer.vue'
import { ref, watch } from "vue";
import { ElMessage } from "element-plus";
import axios from "axios";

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

// 获取数据的方法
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
  display: grid;
  grid-template-columns: 300px 1fr;
  gap: 16px;
}

.filter-panel {
  height: fit-content;
}

.filter-item {
  margin-bottom: 16px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
</style>
