<template>
	<div class="p-6">
		<div class="text-slate-300 text-center">
			总房源数：
			<span
				ref="totalCountTarget"
				class="text-7xl ml-2 mr-2 font-bold font-[Electronic] text-gradient"
			>
				457, 138
			</span>
			条记录
		</div>
		<div class="mt-3 flex flex-wrap">
			<div class="w-1/3 text-center text-slate-400 text-sm">
				金牛区：
				<span ref="city1" class="text-[#5DC5EF] text-3xl font-[Electronic]">
					58, 942
				</span>
			</div>
			<div class="w-1/3 text-center text-slate-400 text-sm">
				成华区：<span
					ref="city2"
					class="text-[#5DC5EF] text-3xl font-[Electronic]"
					>52, 107</span
				>
			</div>
			<div class="w-1/3 text-center text-slate-400 text-sm">
				高新区：<span
					ref="city3"
					class="text-[#5DC5EF] text-3xl font-[Electronic]"
					>48, 635</span
				>
			</div>
			<div class="w-1/3 text-center text-slate-400 text-sm">
				武侯区：<span
					ref="city4"
					class="text-[#5DC5EF] text-3xl font-[Electronic]"
					>45, 888</span
				>
			</div>
			<div class="w-1/3 text-center text-slate-400 text-sm">
				天府新区：<span
					ref="city5"
					class="text-[#5DC5EF] text-3xl font-[Electronic]"
					>42, 101</span
				>
			</div>
			<div class="w-1/3 text-center text-slate-400 text-sm">
				双流区：<span
					ref="city6"
					class="text-[#5DC5EF] text-3xl font-[Electronic]"
					>38, 776</span
				>
			</div>
		</div>
	</div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { CountUp } from 'countup.js'

const props = defineProps({
	data: {
		type: Object,
		required: true
	}
})

const totalCountTarget = ref(null)
const city1 = ref(null)
const city2 = ref(null)
const city3 = ref(null)
const city4 = ref(null)
const city5 = ref(null)
const city6 = ref(null)

onMounted(() => {
	new CountUp(totalCountTarget.value, props.data.total).start()
	new CountUp(city1.value, props.data.hb).start()
	new CountUp(city2.value, props.data.db).start()
	new CountUp(city3.value, props.data.hd).start()
	new CountUp(city4.value, props.data.zn).start()
	new CountUp(city5.value, props.data.xn).start()
	new CountUp(city6.value, props.data.xb).start()
})
</script>

<style lang="scss" scoped></style>
