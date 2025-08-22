<template>
  <div class="w-full h-full relative">
    <!-- 批次选择（用字符串 key，与数据 "0" | "1" | "2" 对齐） -->
    <div class="absolute left-3 top-3 z-10 text-sm text-white flex items-center gap-2">
      <label>选择批次：</label>
      <select v-model="batchKey" class="text-black px-1 py-0.5 rounded">
        <option v-for="k in batchKeys" :key="k" :value="k">{{ '批次' + k }}</option>
      </select>
    </div>

    <div ref="target" class="w-full h-full"></div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import * as echarts from 'echarts'
import mapJson from '@/assets/MapData/china.json'

/**
 * props.data 期望结构：
 * {
 *   categoryData: {
 *     "0": [{ name:"锦江区", value:56 }, ...],
 *     "1": [...],
 *     "2": [...]
 *   },
 *   topData?: {
 *     "0": [{ Name, Longitude, Latitude, Value }, ...],
 *     ...
 *   }
 * }
 */
const props = defineProps({
  data: { type: Object, required: true },
  linkTo: { type: String, default: '/analysis' } // 点击后跳转到的页面
})

const route = useRoute()
const router = useRouter()

const target = ref(null)
let mChart = null

/* 根据数据自动生成批次字符串键，支持 "0"|"1"|"2"... */
const batchKeys = computed(() => {
  const ks = Object.keys(props.data?.categoryData || {})
  ks.sort((a, b) => Number(a) - Number(b))
  return ks
})

/* 当前批次（字符串） */
const batchKey = ref('')

/* 从路由初始化 batch（支持外部带参进入） */
function initBatchFromRoute() {
  const urlKey = route.query.batch != null ? String(route.query.batch) : null
  batchKey.value = (urlKey && batchKeys.value.includes(urlKey))
    ? urlKey
    : (batchKeys.value[0] || '')
}

/* 路由变更时联动（比如其它页 push 到本页面） */
watch(() => route.query.batch, () => {
  initBatchFromRoute()
  renderChart()
})

/* 批次变更：重绘 + 写回 URL，保证刷新/分享不丢状态 */
watch(batchKey, (val) => {
  renderChart()
  router.replace({ path: route.path, query: { ...route.query, batch: val } })
})

onMounted(() => {
  echarts.registerMap('china', mapJson)
  mChart = echarts.init(target.value)
  initBatchFromRoute()
  renderChart()
  bindClick()
})

onBeforeUnmount(() => {
  if (mChart) {
    mChart.off('click')
    mChart.dispose()
    mChart = null
  }
})

/* 点击图表 => 跳转并带参
   - 点击 bar：带 region
   - 点击 effectScatter：可选带 lng/lat/hot（若你的数据有 topData） */
function bindClick() {
  if (!mChart) return
  mChart.off('click')
  mChart.on('click', (params) => {
    const query = { batch: batchKey.value }

    if (params.seriesType === 'bar') {
      // 柱子：params.name 就是区名，比如“锦江区”
      query.region = params.name
    } else if (params.seriesType === 'effectScatter') {
      const v = params.value || []
      query.lng = v[0]
      query.lat = v[1]
      query.hot = v[2]
      // 如果想从点名中解析区名，也可以在这里做正则
      // const m = /(.+?)·/.exec(params.name); if (m) query.region = m[1]
    }

    router.push({ path: props.linkTo, query })
  })
}

function renderChart() {
  if (!mChart || !batchKey.value) return

  const categoryArr = props.data.categoryData?.[batchKey.value] || []
  const topArr = props.data.topData?.[batchKey.value] || []

  const option = {
    backgroundColor: '#142037',
    title: {
      text: `成都市各区房源数分布（批次${batchKey.value}）`,
      left: 'center',
      top: 10,
      textStyle: { color: '#ccc', fontSize: 24 }
    },
    grid: { left: 10, right: 10, top: 60, bottom: 10, containLabel: true },
    geo: {
      show: true,
      map: 'china',
      roam: true,
      zoom: 10,
      center: [104.0668, 30.5728],
      itemStyle: {
        borderColor: 'rgba(147, 235, 248, 1)',
        borderWidth: 1,
        areaColor: {
          type: 'radial', x: 0.5, y: 0.5, r: 0.5,
          colorStops: [
            { offset: 0, color: 'rgba(147, 235, 248, 0)' },
            { offset: 1, color: 'rgba(147, 235, 248, 0.2)' }
          ]
        }
      },
      emphasis: { areaColor: '#389BB7', borderWidth: 0 }
    },
    xAxis: {
      type: 'value',
      position: 'top',
      splitLine: { show: false },
      axisLine: { show: false },
      axisTick: { show: false },
      axisLabel: { color: '#aaa' }
    },
    yAxis: {
      type: 'category',
      axisLine: { show: true, lineStyle: { color: '#ddd' } },
      axisTick: { show: false },
      axisLabel: { interval: 0, color: '#ddd' },
      data: categoryArr.map(i => i.name || '')
    },
    series: [
      {
        zlevel: 1.5,
        type: 'bar',
        itemStyle: { color: '#3398DB' },
        data: categoryArr.map(i => ({ name: i.name, value: i.value }))
      },
      {
        type: 'effectScatter',
        coordinateSystem: 'geo',
        data: (topArr || []).map(i => ({
          name: i?.Name,
          value: [i?.Longitude, i?.Latitude, i?.Value]
        })),
        symbolSize: v => Math.max(6, (v?.[2] || 0) / 4),
        showEffectOn: 'render',
        rippleEffect: { brushType: 'stroke' },
        label: { formatter: '{b}', position: 'right', show: true },
        itemStyle: { color: '#FF9933', shadowBlur: 5, shadowColor: '#FF9933' },
        zlevel: 1
      }
    ]
  }

  mChart.setOption(option, true)
}
</script>

<style scoped>
/* 可按需追加样式 */
</style>
