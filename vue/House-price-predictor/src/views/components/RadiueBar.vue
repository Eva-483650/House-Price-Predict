<template>
  <div class="feature-bar">
    <div class="header">【特征影响力】</div>
    <div ref="chartRef" class="chart"></div>

    <!-- 简单空态 -->
    <div v-if="!hasData" class="empty">
      暂无数据
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, watch, computed } from 'vue'
import * as echarts from 'echarts'

/**
 * 传入数据格式：
 * props.data = {
 *   abnormals: [{ name: string, value: number }, ...]
 * }
 */
const props = defineProps({
  data: {
    type: Object,
    required: true
  },
  // 可选：最多显示多少项（默认显示全部）
  maxItems: {
    type: Number,
    default: 0
  },
  // 可选：是否显示 TopN 高亮
  highlightTopN: {
    type: Number,
    default: 3
  }
})

const chartRef = ref(null)
let chart = null

const list = computed(() => Array.isArray(props.data?.abnormals) ? props.data.abnormals : [])
const hasData = computed(() => list.value.length > 0)

/** 归一 + 排序 + 截断 */
const sortedData = computed(() => {
  const arr = list.value
    .map(d => ({ name: String(d?.name ?? ''), value: Number(d?.value ?? 0) }))
    .filter(d => d.name && Number.isFinite(d.value))

  arr.sort((a, b) => b.value - a.value)
  if (props.maxItems > 0) return arr.slice(0, props.maxItems)
  return arr
})

const totalValue = computed(() => {
  return sortedData.value.reduce((s, d) => s + d.value, 0)
})

/** 颜色：TopN 高亮，其余统一 */
const colorForIndex = (i) => {
  if (i < props.highlightTopN) {
    // 高亮（可换成你项目主色）
    return '#22d3ee' // cyan-400
  }
  return '#60a5fa' // blue-400
}

/** 构建并渲染图表 */
const render = () => {
  if (!chart || !hasData.value) return

  const names = sortedData.value.map(d => d.name)
  const values = sortedData.value.map(d => d.value)
  const maxVal = Math.max(0, ...values)

  chart.setOption({
    backgroundColor: 'transparent',
    grid: {
      top: 12,
      bottom: 12,
	  left:0,
	  right:80,
      containLabel: true
    },
    tooltip: {
      trigger: 'item',
      formatter: (p) => {
        const v = p.value ?? 0
        const pct = totalValue.value > 0 ? (v / totalValue.value * 100) : 0
        return `${p.name}<br/>值：${fmtNum(v)}<br/>占比：${pct.toFixed(1)}%`
      }
    },
    xAxis: {
      type: 'value',
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.25)' } },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.08)' } },
      axisLabel: {
        color: 'rgba(255,255,255,0.8)'
      },
      max: maxVal === 0 ? 1 : undefined
    },
    yAxis: {
      type: 'category',
      data: names,
      inverse: false,
      axisTick: { show: false },
      axisLine: { show: false },
      axisLabel: {
        color: 'rgba(255,255,255,0.9)',
        // 长名称省略
        formatter: (val) => truncate(val, 14)
      }
    },
    series: [{
      type: 'bar',
      data: values.map((v, i) => ({
        value: v,
        itemStyle: { color: colorForIndex(i) }
      })),
      barWidth: 16,
      emphasis: { focus: 'series' },
      label: {
        show: true,
        position: 'right',
        color: 'rgba(255,255,255,0.95)',
        formatter: (p) => {
          const v = p.value ?? 0
          const pct = totalValue.value > 0 ? (v / totalValue.value * 100) : 0
          return `${fmtNum(v)} (${pct.toFixed(1)}%)`
        }
      },
      // 圆角
      itemStyle: {
        borderRadius: [4, 4, 4, 4]
      },
      // 动画
      animationDuration: 500,
      animationEasing: 'quadraticOut'
    }],
    // 自定义 legend：用文本说明 TopN（如需原生 legend 可加 legend 配置）
    title: [
      props.highlightTopN > 0 && sortedData.value.length > 0 ? {
        text: `Top ${Math.min(props.highlightTopN, sortedData.value.length)} 高亮`,
        right: 8,
        top: 8,
        textStyle: { color: 'rgba(255,255,255,0.6)', fontSize: 12, fontWeight: 400 }
      } : null
    ].filter(Boolean)
  }, true)
}

/** 工具函数 */
function fmtNum(n) {
  // 大数友好显示：12,345 / 1.2万 / 3.4亿（按需调整）
  if (!Number.isFinite(n)) return n
  if (n >= 1e8) return (n / 1e8).toFixed(1) + '亿'
  if (n >= 1e4) return (n / 1e4).toFixed(1) + '万'
  return n.toLocaleString()
}
function truncate(s, max = 14) {
  return s && s.length > max ? (s.slice(0, max) + '…') : s
}

/** 生命周期 */
const handleResize = () => chart && chart.resize()

onMounted(() => {
  if (chartRef.value) {
    chart = echarts.init(chartRef.value)
    if (hasData.value) render()
    window.addEventListener('resize', handleResize)
  }
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  if (chart) {
    chart.dispose()
    chart = null
  }
})

/** 监听数据变化重绘 */
watch(
  () => props.data,
  () => {
    if (!chart) return
    if (hasData.value) render()
    else chart.clear()
  },
  { deep: true }
)
</script>

<style scoped>
.feature-bar {
  position: relative;
  width: 100%;
  height: 100%;
  color: #fff;
}
.header {
  margin-bottom: 8px;
  font-weight: 600;
}
.chart {
  width: 100%;
  height: 360px; /* 可按容器需要调整高度 */
}
.empty {
  position: absolute;
  inset: 0 0 0 0;
  display: flex;
  align-items: center;
  justify-content: center;
  color: rgba(255,255,255,0.6);
  pointer-events: none;
}
</style>
