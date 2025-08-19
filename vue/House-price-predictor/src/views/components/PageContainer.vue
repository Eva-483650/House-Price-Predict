<script setup>
defineProps({
  title: {
    required: true,
    type: String
  }
})
</script>

<template>
  <el-card class="page-container">
    <!-- Header 区域 -->
    <template #header>
      <div class="header">
        <span class="title">{{ title }}</span>
        <div class="extra">
          <slot name="extra"></slot>
        </div>
      </div>
    </template>

    <!-- Body 内容区 -->
    <div class="page-body">
      <slot></slot>
    </div>
  </el-card>
</template>

<style lang="scss" scoped>
.page-container {
  width: 100%;
  height: 100%;      
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  background-color: #1e2125; // 深灰背景
  color: #eceff1;            // 主文字白灰
  border: 1px solid #263238; 

// 覆盖 el-card 自带分割线
  ::v-deep(.el-card__header) {
    border-bottom: 1px solid #263238 !important;
    background-color: transparent;
  }

  // header 区域
  .header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    .title {
      font-size: 16px;
      font-weight: bold;
      color: #ffffff;
    }
  }
    .extra {
      color: #78909c;  // 扩展内容浅灰蓝
      > * {
        color: inherit;
      }
    }
  // body 区域
  .page-body {
    flex: 1;           
    min-width: 1250px;
    min-height: 200px; 
    box-sizing: border-box;
    background-color: #1e2125; // 与卡片统一深灰
    color: #eceff1;            // 文字白灰
  }
}
</style>
