<template>
  <div class="analysis-container text-white p-4">
    <!-- 筛选面板 -->
    <div class="filter-panel bg-[rgba(30,41,59,0.6)] p-4 rounded-xl">
      <el-form :model="filters" :rules="rules" ref="formRef" label-width="80px" class="w-full">
        <h2>筛选条件</h2>
        <br>
        <!-- 区域 -->
        <div class="filter-item w-full">
          <span class="mb-1">区域：</span>
          <el-select v-model="filters.region" placeholder="请选择区域" clearable class="w-full" popper-class="dark-dropdown">
            <el-option v-for="item in regionOptions" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </div>

        <!-- 面积区间 -->
        <div class="filter-item w-full">
          <span class="mb-1">面积区间：</span>
          <el-slider v-model="filters.areaRange" range :min="20" :max="500" :step="10" />
          <div>{{ filters.areaRange[0] }}㎡ - {{ filters.areaRange[1] }}㎡</div>
        </div>

        <!-- 价格区间 -->
        <div class="filter-item w-full">
          <span class="mb-1">价格区间：</span>
          <el-slider v-model="filters.priceRange" range :min="10" :max="1000" :step="10" />
          <div>{{ filters.priceRange[0] }}万 - {{ filters.priceRange[1] }}万</div>
        </div>

        <!-- 户型输入：左右布局 -->
<<<<<<< HEAD
 <!-- 户型输入：左右布局 -->
        <el-form-item label="户型" required>
          <div class="flex gap-2 w-full">
            <!-- 几室 -->
            <el-form-item prop="rooms" class="flex-1 mb-0">
              <el-input-number
                v-model="filters.rooms"
                :min="1"
                :step="1"
                placeholder="几室"
                style="width: 100%;"
              />
            </el-form-item>

            <!-- 几厅 -->
            <el-form-item prop="halls" class="flex-1 mb-0">
              <el-input-number
                v-model="filters.halls"
                :min="1"
                :step="1"
                placeholder="几厅"
                style="width: 100%;"
              />
            </el-form-item>
          </div>
        </el-form-item>
=======
        <div class="filter-item-house w-full flex gap-2 items-center">
          <span>户型：</span>
          <el-input
            v-model.number="filters.rooms"
            placeholder="几室"
            style="width: 40%;"
          ></el-input>
          <el-input
            v-model.number="filters.halls"
            placeholder="几厅"
            style="width: 40%;"
          ></el-input>
        </div>
>>>>>>> fed74577a1a5f42c6541ff436be506c98ca0ff4a

        <el-button type="primary" @click="submitForm" class="mt-2 w-full">查询</el-button>
      </el-form>
    </div>

    <!-- 数据展示 -->
    <div class="data-panel bg-[rgba(30,41,59,0.6)] p-4 rounded-xl flex-1 ml-6">
      <h2 class="text-lg font-semibold mb-4">数据结果</h2>
      <br>
      <el-skeleton v-if="loading" rows="5" animated class="w-full" />
      <div v-else class="w-full">
        <pre v-if="analysisData">{{ analysisData }}</pre>
        <div v-else class="text-gray-400">暂无数据</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from "vue";
// import axios from "axios";

const formRef = ref(null);

const filters = ref({
  region: "",
  areaRange: [50, 200],
  priceRange: [50, 500],
  rooms: null,
  halls: null
});

const rules = {
  rooms: [
    { required: true, message: '请输入几室', trigger: 'change' },
    { type: 'number', min: 1, message: '必须为正整数', trigger: 'change' }
  ],
  halls: [
    { required: true, message: '请输入几厅', trigger: 'change' },
    { type: 'number', min: 1, message: '必须为正整数', trigger: 'change' }
  ]
}

const analysisData = ref(null);
const loading = ref(false);

const regionOptions = [
  { label: "全部", value: "" },
  { label: "锦江区", value: "锦江区" },
  { label: "青羊区", value: "青羊区" },
  { label: "金牛区", value: "金牛区" },
  { label: "武侯区", value: "武侯区" },
  { label: "成华区", value: "成华区" },
  { label: "龙泉驿区", value: "龙泉驿区" },
  { label: "青白江区", value: "青白江区" },
  { label: "新都区", value: "新都区" },
  { label: "温江区", value: "温江区" },
  { label: "双流区", value: "双流区" },
  { label: "郫都区", value: "郫都区" },
  { label: "新津区", value: "新津区" },
  { label: "都江堰市", value: "都江堰市" },
  { label: "彭州市", value: "彭州市" },
  { label: "邛崃市", value: "邛崃市" },
  { label: "崇州市", value: "崇州市" },
  { label: "简阳市", value: "简阳市" },
  { label: "金堂县", value: "金堂县" },
  { label: "大邑县", value: "大邑县" },
  { label: "蒲江县", value: "蒲江县" }
]


const fetchAnalysisData = async () => {
  try {
    loading.value = true;
    const { data } = await axios.get("/api/analysis_data", {
      params: filters.value
    });
    analysisData.value = data && Object.keys(data).length ? data : null;
  } catch (err) {
    ElMessage.error("获取数据失败");
    analysisData.value = null;
  } finally {
    loading.value = false;
  }
};

const submitForm = () => {
  formRef.value.validate((valid) => {
    if (valid) {
      fetchAnalysisData();
    }
  });
};

// 监听其他筛选器变化自动请求数据
watch(
  [() => filters.value.region, () => filters.value.areaRange, () => filters.value.priceRange, () => filters.value.rooms, () => filters.value.halls],
  fetchAnalysisData,
  { deep: true }
);

// 初始化获取一次
fetchAnalysisData();
</script>

<style scoped>
.analysis-container {
  display: flex;
  flex-direction: row;
  height: 100%;
}

.filter-panel {
  flex: 1;
  max-width: 400px;
  padding: 20px;
}

.data-panel {
  flex: 2;
  margin-left: 14px;
}

.filter-item{
  margin-bottom: 16px;
  display: flex;
  flex-direction: column;
  width: 100%;

}

.filter-item-house {
  margin-bottom: 16px;
  display: flex;
  flex-direction: row;
  width: 100%;

}

:deep(.dark-dropdown) {
  background-color: rgba(30, 41, 59, 0.9);
  color: #fff;
}
</style>
