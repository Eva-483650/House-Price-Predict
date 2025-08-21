<template>
	<div 
  class="flex flex-1 text-white p-2 overflow-hidden" 
  v-if="data"
  >
  <div class="flex-1 h-full mr-2 bg-[rgba(30,41,59,0.4)] p-3 flex flex-col">
    <HorizontalBar class="flex-3 pb-4" :data="data.regionData" />
    <RadarBar class="flex-2 pb-4" :data="data.riskData" />
    <!-- <Relation class="flex-1" :data="data.relationData" /> -->
  </div>
  <div class="w-1/2 mr-2 flex flex-col h-full">
    <TotalData class="flex-none bg-[rgba(30,41,59,0.4)] p-3" :data="data.totalData" />
    <MapChart class="flex-1 bg-[rgba(30,41,59,0.4)] p-3 mt-2" :data="data.mapData" />
    <!-- <RadarBar class="flex-3 bg-[rgba(30,41,59,0.6)] p-3" :data="data.riskData" /> -->
  
  </div>
  <div class="flex-1 bg-[rgba(30,41,59,0.4)] p-3 flex flex-col">
    <VerticalBar class="flex-1 pb-4" :data="data.serverData" />
    <RadiueBar class="flex-1 pb-4" :data="data.abnormalData" />
    <WordCloud class="flex-1 " :data="data.wordCloudData" />
  </div>
</div>

</template>




<script setup>
import HorizontalBar from './components/HorizontalBar.vue'
import RadarBar from './components/RadarBar.vue'
// import Relation from './components/Relation.vue'
import TotalData from './components/TotalData.vue'
import MapChart from './components/MapChart.vue'
import VerticalBar from './components/VerticalBar.vue'
import RadiueBar from './components/RadiueBar.vue'
import WordCloud from './components/WordCloud.vue'
import { ref } from 'vue'	
// import { getVisualization } from '@/api/visualization'
import testData from '../api/data.json'

const data = ref(null)
// const loading = ref(true)  // 控制 loading 状态
// let loadingTimer = null
// const loadData = async () => {
//   // 延迟 300ms 才显示 loading
//   loadingTimer = setTimeout(() => {
//     loading.value = true
//   }, )

//   try {
//     data.value = await getVisualization()
//     console.log("获取数据:", data)
//   } catch (err) {
//     console.error(err)
//   } finally {
//     // 清除定时器
//     clearTimeout(loadingTimer)
//     loading.value = false
//   }
// }

const loadData = () => { 
  data.value=testData
  console.log("获取数据:", data.value)
}

loadData()

// setInterval(() => {
// 	loadData()
// }, 3000)

</script>
