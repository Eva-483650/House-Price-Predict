<template>
	<div>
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

/* 根据数据自动生成批次字符串键 */
const batchKeys = computed(() => {
  const ks = Object.keys(props.data?.categoryData || {})
  ks.sort((a, b) => Number(a) - Number(b))
  return ks
})

/* 当前批次（字符串） */
const batchKey = ref('')

/* 从路由初始化 batch（带参） */
function initBatchFromRoute() {
  const urlKey = route.query.batch != null ? String(route.query.batch) : null
  batchKey.value = (urlKey && batchKeys.value.includes(urlKey))
    ? urlKey
    : (batchKeys.value[0] || '')
}

/* 路由变更时联动 */
watch(() => route.query.batch, () => {
  initBatchFromRoute()
  renderChart()
})

/* 批次变更 */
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

function bindClick() {
  if (!mChart) return
  mChart.off('click')
  mChart.on('click', (params) => {
    const query = { batch: batchKey.value }

    if (params.seriesType === 'bar') {
      // 柱子：params.name 区名
      query.region = params.name
    } else if (params.seriesType === 'effectScatter') {
      const v = params.value || []
      query.lng = v[0]
      query.lat = v[1]
      query.hot = v[2]
      // const m = /(.+?)·/.exec(params.name); if (m) query.region = m[1]
    }

    router.push({ path: props.linkTo, query })
  })
}

const renderChart = () => {
	// echarts 渲染
	echarts.registerMap('china', mapJson)

	let options = {
		// 时间线，提供了在多个 ECharts option 间进行切换
		timeline: {
			// 数据
			data: props.data.voltageLevel,
			// 类目轴
			axisType: 'category',
			// 自动切换
			autoPlay: true,
			// 间隔时间
			playInterval: 3000,
			// 位置
			left: '10%',
			right: '10%',
			bottom: '0%',
			width: '80%',
			// 轴的文本标签
			label: {
				// 默认状态
				normal: {
					textStyle: {
						color: '#ddd'
					}
				},
				// 高亮状态
				emphasis: {
					textStyle: {
						color: '#fff'
					}
				}
			},
			// 文字大小
			symbolSize: 10,
			// 线的样式
			lineStyle: {
				color: '#555'
			},
			// 选中点的样式
			checkpointStyle: {
				borderColor: '#888',
				borderWidth: 2
			},
			// 控件样式
			controlStyle: {
				// 上一步按钮
				showNextBtn: true,
				// 下一步按钮
				showPrevBtn: true,
				// 默认样式
				normal: {
					color: '#666',
					borderColor: '#666'
				},
				// 高亮样式
				emphasis: {
					color: '#aaa',
					borderColor: '#aaa'
				}
			}
		},
		// 柱形图右侧展示
		baseOption: {
			grid: {
				right: '2%',
				top: '15%',
				bottom: '10%',
				width: '20%'
			},

			// 中国地图
			geo: {
				// 展示
				show: true,
				// 中国地图
				map: 'china',
				// 开启缩放
				roam: true,
				// 初始缩放
				zoom: 10,
				// 中心点
				center: [104.0668, 30.5728],
				// 默认状态的省份样式
				itemStyle: {
					normal: {
						// 边框色值
						borderColor: 'rgba(147, 235, 248, 1)',
						// 边框宽度
						borderWidth: 1,
						// 区域颜色
						areaColor: {
							// 经向色值
							type: 'radial',
							x: 0.5,
							y: 0.5,
							r: 0.5,
							colorStops: [
								// 0% 处的颜色
								{
									offset: 0,
									color: 'rgba(147, 235, 248, 0)'
								},
								// 100% 处的颜色
								{
									offset: 1,
									color: 'rgba(147, 235, 248, .2)'
								}
							],
							// 缺省为 false
							globalCoord: false
						}
					},
					// 鼠标移入的色值
					emphasis: {
						areaColor: '#389BB7',
						borderWidth: 0
					}
				}
			}
		},
		// 绑定时间轴的多个图表
		options: []
	}

	// 为每一年度的图表添加数据
	props.data.voltageLevel.forEach((item, index) => {
		options.options.push({
			// 背景色
			backgroundColor: '#142037',
			title: [
				// 主标题，对应地图
				{
					text: '二手房房价数据统计',
					left: '0%',
					top: '0',
					textStyle: {
						color: '#ccc',
						fontSize: 30
					}
				},
				// 副标题，对应柱形图
				{
					id: 'statistic',
					text: item + '房价数据统计情况',
					right: '0%',
					top: '4%',
					textStyle: {
						color: '#ccc',
						fontSize: 20
					}
				}
			],
			// X 轴配置
			xAxis: {
				// 数据轴
				type: 'value',
				// 脱离 0 值比例
				scale: true,
				// 位置
				position: 'top',
				// 不显示分割线
				splitLine: {
					show: false
				},
				// 不显示轴线
				axisLine: {
					show: false
				},
				// 不显示刻度尺
				axisTick: {
					show: false
				},
				// 类别文字
				axisLabel: {
					margin: 2,
					textStyle: {
						color: '#aaa'
					}
				}
			},
			// Y 轴
			yAxis: {
				// 选项轴
				type: 'category',
				// 轴线
				axisLine: {
					show: true,
					lineStyle: {
						color: '#ddd'
					}
				},
				// 轴刻度
				axisTick: {
					show: false,
					lineStyle: {
						color: '#ddd'
					}
				},
				// 轴标签
				axisLabel: {
					interval: 0,
					textStyle: {
						color: '#ddd'
					}
				},
				// 根据年份，获取对应数据
				data: props.data.categoryData[item].map((item) => item.name)
			},
			// 核心配置
			series: [
				// 柱形图
				{
					zlevel: 1.5,
					// 柱形图
					type: 'bar',
					// 每个柱子的色值
					itemStyle: {
						normal: {
							color: props.data.colors[index]
						}
					},
					// 根据年份，获取对应数据
					data: props.data.categoryData[item].map((item) => item.value)
				},
				// 散点图
				{
					// 散点（气泡）图
					type: 'effectScatter',
					// 使用地理坐标系
					coordinateSystem: 'geo',
					// 数据
					data: props.data.topData[item],
					// 标记大小
					symbolSize: function (val) {
						return val[2] / 3000
					},
					// 绘制完成后显示特效
					showEffectOn: 'render',
					// 展示涟漪特效
					rippleEffect: {
						brushType: 'stroke'
					},
					// 文字
					label: {
						normal: {
							formatter: '{b}',
							position: 'right',
							show: true,
							textStyle: {
								fontSize: 10, // 你想要的字号
							}
						}
					},
					// 每一项的配置
					itemStyle: {
						normal: {
							color: props.data.colors[index],
							// 阴影配置
							shadowBlur: 5,
							shadowColor: props.data.colors[index]
						}
					},
					zlevel: 1
				}
			]
		})
	})

	mChart.setOption(options)
}
</script>

<style lang="scss" scoped></style>