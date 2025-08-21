<template>
    <div>
        <div style="margin-bottom: 16px;">
            <label>选择批次：</label>
            <select v-model="batchIndex">
                <option v-for="i in 10" :key="i" :value="i">{{ '批次' + i }}</option>
            </select>
        </div>
        <div ref="target" class="w-full h-full"></div>
    </div>
</template>

<script setup>
import { onMounted, ref, watch } from 'vue'
import * as echarts from 'echarts'
import mapJson from '@/assets/MapData/china.json'

const props = defineProps({
    data: {
        type: Object,
        required: true
    }
})

const batchIndex = ref(1) // 默认批次为1

const target = ref(null)
let mChart = null

onMounted(() => {
    mChart = echarts.init(target.value)
    renderChart()
})

watch(batchIndex, () => {
    renderChart()
})

const renderChart = () => {
    if (!props.data || !props.data.categoryData || !props.data.topData) return
    echarts.registerMap('china', mapJson)

    const batchKey = batchIndex.value
    // 用字符串key取值
    const categoryArr = props.data.categoryData[String(batchKey)] || []
    const topArr = props.data.topData[String(batchKey)] || []

    let option = {
        backgroundColor: '#142037',
        title: {
            text: `成都市各区房源数分布（批次${batchKey}）`,
            left: 'center',
            top: '10',
            textStyle: {
                color: '#ccc',
                fontSize: 24
            }
        },
        geo: {
            show: true,
            map: 'china',
            roam: true,
            zoom: 10,
            center: [104.0668, 30.5728],
            itemStyle: {
                normal: {
                    borderColor: 'rgba(147, 235, 248, 1)',
                    borderWidth: 1,
                    areaColor: {
                        type: 'radial',
                        x: 0.5,
                        y: 0.5,
                        r: 0.5,
                        colorStops: [
                            { offset: 0, color: 'rgba(147, 235, 248, 0)' },
                            { offset: 1, color: 'rgba(147, 235, 248, .2)' }
                        ],
                        globalCoord: false
                    }
                },
                emphasis: {
                    areaColor: '#389BB7',
                    borderWidth: 0
                }
            }
        },
        xAxis: {
            type: 'value',
            scale: true,
            position: 'top',
            splitLine: { show: false },
            axisLine: { show: false },
            axisTick: { show: false },
            axisLabel: { margin: 2, textStyle: { color: '#aaa' } }
        },
        yAxis: {
            type: 'category',
            axisLine: { show: true, lineStyle: { color: '#ddd' } },
            axisTick: { show: false, lineStyle: { color: '#ddd' } },
            axisLabel: { interval: 0, textStyle: { color: '#ddd' } },
            data: categoryArr.map(item => item.name)
        },
        series: [
            {
                zlevel: 1.5,
                type: 'bar',
                itemStyle: { normal: { color: '#3398DB' } },
                data: categoryArr.map(item => item.value)
            },
            {
                type: 'effectScatter',
                coordinateSystem: 'geo',
                data: topArr.map(item => ({
                    name: item.Name,
                    value: [item.Longitude, item.Latitude, item.Value]
                })),
                symbolSize: function (val) {
                    return val[2] / 4
                },
                showEffectOn: 'render',
                rippleEffect: { brushType: 'stroke' },
                label: {
                    normal: {
                        formatter: '{b}',
                        position: 'right',
                        show: true
                    }
                },
                itemStyle: {
                    normal: {
                        color: '#FF9933',
                        shadowBlur: 5,
                        shadowColor: '#FF9933'
                    }
                },
                zlevel: 1
            }
        ]
    }

    mChart.setOption(option)
}
</script>

<style lang="scss" scoped></style>