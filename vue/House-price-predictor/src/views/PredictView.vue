<template>
  <div class="prediction-page flex h-full p-2 text-white gap-4">
    <!-- 左侧表单 2/3 -->
    <div class="flex-[2] bg-[rgba(30,41,59,0.6)] p-4 rounded-xl flex flex-col">
      <h2 class="text-lg font-semibold mb-4">房屋信息</h2>
      <br>
      <div class="form-item">
        <span>区域：</span>
        <el-select v-model="form.region" placeholder="请选择区域" clearable popper-class="dark-dropdown">
          <el-option v-for="item in regionOptions" :key="item.value" :label="item.label" :value="item.value" />
        </el-select>
      </div>

      <div class="form-item">
        <span>面积 (㎡)：</span>
        <el-input-number v-model="form.area" :min="10" :max="500" :step="1" />
      </div>

      <div class="form-item">
        <span>户型：</span>
        <el-select v-model="form.houseType" placeholder="请选择户型" clearable popper-class="dark-dropdown">
          <el-option v-for="item in houseTypeOptions" :key="item.value" :label="item.label" :value="item.value" />
        </el-select>
      </div>

      <div class="form-item">
        <span>楼层：</span>
        <el-select v-model="form.floor" placeholder="可选" clearable popper-class="dark-dropdown">
          <el-option v-for="item in floorOptions" :key="item" :label="item" :value="item" />
        </el-select>
      </div>

      <div class="form-item">
        <span>朝向：</span>
        <el-select v-model="form.orientation" placeholder="可选" clearable popper-class="dark-dropdown">
          <el-option v-for="item in orientationOptions" :key="item" :label="item" :value="item" />
        </el-select>
      </div>

      <div class="form-item">
        <span>建成年份：</span>
        <el-input-number v-model="form.yearBuilt" :min="1900" :max="2025" :step="1" placeholder="可选" />
      </div>

      <el-button type="primary" @click="submitPrediction" :loading="loading">开始预测</el-button>
    </div>

  <!-- 右侧雷达图 1/3 -->
<div class="flex-[1] bg-[rgba(30,41,59,0.6)] p-4 rounded-xl flex flex-col">
  <h2 class="text-lg font-semibold mb-4">影响因素雷达图</h2>
  <div class="flex-1 flex justify-center items-center">
    <RadiueBar v-if="data" class="radar-chart" :data="data.abnormalData" />
    <div v-else class="text-center text-gray-400">暂无数据</div>
  </div>
</div>

    <!-- 弹窗显示预测结果 -->
    <el-dialog
      v-model="showResult"
      title="预测结果"
      width="400px"
      :before-close="() => showResult = false"
    >
      <div class="text-2xl font-bold text-cyan-400 mb-4 text-center">
        {{ prediction.priceRange[0] }} 万 - {{ prediction.priceRange[1] }} 万
      </div>
      <div>
        <h3 class="font-semibold mb-2">权重因素</h3>
        <ul class="list-disc ml-4">
          <li v-for="item in prediction.factors" :key="item.name">
            {{ item.name }}: {{ item.value }}%
          </li>
        </ul>
      </div>
      <span slot="footer" class="dialog-footer">
        <el-button @click="showResult = false">关闭</el-button>
      </span>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import RadiueBar from './components/RadiueBar.vue'
import axios from 'axios'
import { getVisualization } from '@/api/visualization'

const form = ref({
  region: '',
  area: 100,
  houseType: '',
  floor: '',
  orientation: '',
  yearBuilt: ''
})

const regionOptions = [
  { label: '天河区', value: '天河区' },
  { label: '海珠区', value: '海珠区' },
  { label: '越秀区', value: '越秀区' }
]
const houseTypeOptions = [
  { label: '一居室', value: '1室' },
  { label: '二居室', value: '2室' },
  { label: '三居室', value: '3室' },
  { label: '四居室', value: '4室' }
]
const orientationOptions = ['南', '北', '东', '西', '南北']
const floorOptions = ['低层', '中层', '高层']

const loading = ref(false)
const prediction = ref({ priceRange: [0,0], factors: [] })
const showResult = ref(false)

const data = ref(null)
let loadingTimer = null
const loadData = async () => {
  loadingTimer = setTimeout(() => {
    loading.value = true
  }, 300)
  try {
    data.value = await getVisualization()
    console.log("获取数据:", data.value)
  } catch (err) {
    console.error(err)
  } finally {
    clearTimeout(loadingTimer)
    loading.value = false
  }
}
loadData()
setInterval(() => { loadData() }, 3000)

const submitPrediction = async () => {
  loading.value = true
  try {
    const { data } = await axios.post('/api/predict', form.value)
    prediction.value = data
    showResult.value = true
  } catch (err) {
    console.error(err)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.prediction-page {
  height: 100%;
}

.form-item {
  margin-bottom: 16px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

:deep(.dark-dropdown) {
  background-color: rgba(30,41,59,0.9);
  color: #fff;
}
/* 样式 */
.radar-chart {
  width: 100%;
  max-width: 400px; /* 可根据需要调整最大宽度 */
  height: 100%;
  max-height: 400px; /* 可根据需要调整最大高度 */
}

</style>
