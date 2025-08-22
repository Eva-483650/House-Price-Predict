<template>
  <div class="prediction-page flex h-full p-4 text-white gap-4">
    <!-- 左侧表单 2/3 -->
    <el-form 
      :model="form" 
      :rules="rules" 
      ref="formRef" 
      label-width="80px"
      class="flex-[2] bg-[rgba(30,41,59,0.6)] p-6 flex flex-col"
    >
      <h2 class="text-lg font-semibold mb-6">房屋信息</h2>
    <br>
      <el-form-item label="区域" prop="region">
        <el-select v-model="form.region" placeholder="请选择区域" clearable popper-class="dark-dropdown">
          <el-option v-for="item in regionOptions" :key="item.value" :label="item.label" :value="item.value" />
        </el-select>
      </el-form-item>

      <el-form-item label="面积 (㎡)" prop="area">
        <el-input-number v-model="form.area" :min="10" :max="500" :step="1" />
      </el-form-item>

      <!-- 户型：左右两个输入框 -->
      <el-form-item label="户型" required>
        <div class="flex gap-2">
          <el-form-item prop="rooms" class="flex-1 mb-0">
            <el-input v-model.number="form.rooms" placeholder="几室"></el-input>
          </el-form-item>
          <el-form-item prop="halls" class="flex-1 mb-0">
            <el-input v-model.number="form.halls" placeholder="几厅"></el-input>
          </el-form-item>
        </div>
      </el-form-item>

      <el-form-item label="楼层" prop="floor">
        <el-select v-model="form.floor" placeholder="可选" clearable popper-class="dark-dropdown">
          <el-option v-for="item in floorOptions" :key="item" :label="item" :value="item" />
        </el-select>
      </el-form-item>

      <!-- <el-form-item label="朝向" prop="orientation">
        <el-select v-model="form.orientation" placeholder="可选" clearable popper-class="dark-dropdown">
          <el-option v-for="item in orientationOptions" :key="item" :label="item" :value="item" />
        </el-select>
      </el-form-item> -->

      <!-- ✅ 替换原来的朝向表单项 -->
<el-form-item label="朝向" prop="orientation">
  <el-select
    v-model="form.orientation"
    placeholder="可多选"
    clearable
    multiple
    collapse-tags
    collapse-tags-tooltip
    :max-collapse-tags="2"
    popper-class="dark-dropdown"
  >
    <el-option
      v-for="item in orientationOptions"
      :key="item"
      :label="item"
      :value="item"
    />
  </el-select>
</el-form-item>
      <el-form-item label="建成年份" prop="yearBuilt">
        <el-input-number v-model="form.yearBuilt" :min="1900" :max="2025" :step="1" placeholder="可选" />
      </el-form-item>
<el-form-item label="装修" prop="decorate">
  <el-select v-model="form.decorate" clearable>
    <el-option label="精装" value="精装" />
    <el-option label="简装" value="简装" />
    <el-option label="其他" value="其他" />
  </el-select>
</el-form-item>

      <el-button type="primary" @click="submitPrediction" :loading="loading" style="width: 60%;margin-left: 170px;">开始预测</el-button>
    </el-form>

    <!-- 右侧雷达图 1/3 -->
    <div class="flex-[1.5] bg-[rgba(30,41,59,0.6)] p-4 rounded-xl flex flex-col">
      <h2 class="text-lg font-semibold mb-4">影响因素雷达图</h2>
    <br>

      <div class="flex-1">
        <RadiueBar v-if="data" class="radar-chart flex-1" :data="data.abnormalData" />
        <div v-else class="text-center text-gray-400 mt-20">暂无数据</div>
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
        <template v-if="prediction.priceRange[0] && prediction.priceRange[1]">
          {{ prediction.priceRange[0] }} 万 - {{ prediction.priceRange[1] }} 万
        </template>
        <template v-else>
          暂无预测结果
        </template>
      </div>
      <!-- <div v-if="prediction.factors && prediction.factors.length">
        <h3 class="font-semibold mb-2">权重因素</h3>
        <ul class="list-disc ml-4">
          <li v-for="item in prediction.factors" :key="item.name">
            {{ item.name }}: {{ item.value }}%
          </li>
        </ul>
      </div> -->
      <span slot="footer" class="dialog-footer">
        <el-button @click="showResult = false">关闭</el-button>
      </span>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import RadiueBar from './components/RadiueBar.vue'
// import axios from 'axios'
// import { getVisualization } from '@/api/visualization'
import testData from '../api/data 备用别改.json'
import { postPredict } from '@/api/predict'

const formRef = ref(null)

const form = ref({
  region: '',
  area: 100,
  rooms: null,
  halls: null,
  floor: '',
  orientation: [],
  yearBuilt: ''
})

const rules = {
  rooms: [
    { required: true, message: '请输入几室', trigger: 'blur' },
    { pattern: /^[1-9]\d*$/, message: '必须为正整数', trigger: 'blur' }
  ],
  halls: [
    { required: true, message: '请输入几厅', trigger: 'blur' },
    { pattern: /^[1-9]\d*$/, message: '必须为正整数', trigger: 'blur' }
  ]
}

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

const orientationOptions = ['南', '北', '东', '西', '东南','东北','西南','西北']
const floorOptions = ['低层', '中层', '高层']

const loading = ref(false)
const prediction = ref({ priceRange: [0,0], factors: [] })
const showResult = ref(false)

const data = ref(null)
// let loadingTimer = null
const loadData = () => { 
  data.value=testData
  console.log("获取数据:", data.value)
}

loadData()
// const loadData = async () => {
//   loadingTimer = setTimeout(() => {
//     loading.value = true
//   }, 300)
//   try {
//     data.value = await getVisualization()
//   } catch (err) {
//     console.error(err)
//   } finally {
//     clearTimeout(loadingTimer)
//     loading.value = false
//   }
// }
// loadData()
// setInterval(() => { loadData() }, 3000)

// const submitPrediction = async () => {
//   formRef.value.validate(async valid => {
//     if (!valid) return
//     loading.value = true
//     try {
//       const { data } = await axios.post('/api/predict', form.value)
//       // 保证即使返回空数据也有弹窗
//       prediction.value = data || { priceRange: [0,0], factors: [] }
//       showResult.value = true
//     } catch (err) {
//       console.error(err)
//       prediction.value = { priceRange: [0,0], factors: [] }
//       showResult.value = true
//     } finally {
//       loading.value = false
//     }
//   })
// }

const submitPrediction = async () => {
  formRef.value.validate(async (valid) => {
    if (!valid) return
    loading.value = true
    try {
      // 1) 把前端字段映射成后台需要的 JSON
      const payload = {
        region: form.value.region,            // “地区/区县”
        area: Number(form.value.area),        // 面积
        rooms: Number(form.value.rooms),
        halls: Number(form.value.halls),
        floor: form.value.floor || '中层',     // 低层/中层/高层
        orientation: form.value.orientation || [], // 多选，如 ['南','东南']
        yearBuilt: form.value.yearBuilt ? Number(form.value.yearBuilt) : null,

        // 可选字段：你现在表单没有的，这里给默认/占位（后端会再容错）
        decorate: '其他',
        houseType: '普通住宅',
        followers: 0,
        pubTime: '一年以前发布',
        lng: null,
        lat: null,
        avgUnitPriceByDistrict: null
      }

      const { data } = await postPredict(payload)

      // 2) 展示结果（兼容空）
      prediction.value = data || { priceRange: [0,0], factors: [] }
      showResult.value = true
    } catch (e) {
      console.error(e)
      prediction.value = { priceRange: [0,0], factors: [] }
      showResult.value = true
    } finally {
      loading.value = false
    }
  })
}

</script>

<style scoped>
.prediction-page {
  height: 100%;
  gap: 20px;
}

:deep(.dark-dropdown) {
  background-color: rgba(30,41,59,0.9);
  color: #fff;
}

.radar-chart {
  width: 100%;
  height: 100%;
  margin-right: 20px;
}
.el-form-item { 
  display: flex; 
  flex-direction: row; 
  gap: 10px; 
  max-width: 100%;
  }

</style>
