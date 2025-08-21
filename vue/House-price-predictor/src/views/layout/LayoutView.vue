<template>
  <el-container class="layout-container">
    <el-aside :width="isCollapse ? '64px' : '150px'">
      <div class="aside-header">
        <img
          src="@/assets/imgs/icon.png"
          alt="logo"
          class="logo-icon"
        />
        <h1 v-if="!isCollapse" class="logo-text">房价预测</h1>
      </div>

      <el-menu
        class="el-menu"
        :close-on-click-outside="true"
        :collapse="isCollapse"
        :default-active="$route.path"
        router
      >
        <el-menu-item index="/home">
          <el-icon><DataBoard /></el-icon>
          <span>数据总览</span>
        </el-menu-item>
        <el-menu-item index="/analysis">
          <el-icon><TrendCharts /></el-icon>
          <span>数据探索</span>
        </el-menu-item>
        <el-menu-item index="/predict">
          <el-icon><Cpu /></el-icon>
          <span>房价预测</span>
        </el-menu-item>
        <el-menu-item index="/test">
          <el-icon><Location /></el-icon>
          <span>实时地图</span>
        </el-menu-item>
        <el-menu-item index="/test2">
  <el-icon><Histogram  /></el-icon>
  <span>价格热图</span>
</el-menu-item>
      </el-menu>

      <div class="collapse-toggle-wrapper">
        <el-button
          :icon="isCollapse ? DArrowRight : DArrowLeft"
          @click="isCollapse = !isCollapse"
          circle
          class="collapse-button"
        />
      </div>
    </el-aside>
    <el-container class="main-container">
      <el-main>
        <router-view></router-view>
      </el-main>
      
      <el-footer>JLU House Price Predict</el-footer>
    </el-container>
  </el-container>
</template>

<script setup>
import { DataBoard, TrendCharts, Cpu, DArrowRight, DArrowLeft, Location,Histogram  } from '@element-plus/icons-vue'
import { ref } from 'vue'

const isCollapse = ref(true)
</script>

<style lang="scss" scoped>
/* 暗黑科技高级感配色 */
$aside-bg-color: #121416;       // 极深黑灰，侧边栏
$menu-text-color: #b0bec5;      // 白蓝灰，菜单文字
$menu-active-bg: #1e272c;       // 深灰高亮背景
$menu-active-text: #00bcd4;     // 亮青蓝色，高亮文字
$logo-text-color: #ffffff;      // logo 白色
$footer-bg-color: #1c1f23;      // 深灰，底部
$collapse-btn-color: #78909c;   // 收缩按钮默认颜色
$collapse-btn-hover: #00bcd4;   // 收缩按钮悬停亮蓝

.layout-container {
  height: 100vh;
  width: 100%;
  display: flex;

  .el-aside {
    display: flex;
    flex-direction: column;
    align-items: center;
    transition: width 0.3s ease;
    background-color: $aside-bg-color;
    color: $menu-text-color;

    .aside-header {
      margin-top: 20px;
      height: 60px;
      display: flex;
      align-items: center;
      padding: 0 10px;
      .logo-icon {
        width: 32px;
        height: 32px;
        margin: auto;
      }
      .logo-text {
        font-size: 20px;
        font-weight: bold;
        color: $logo-text-color;
      }
    }

    .el-menu {
      border-right: none;
      background-color: $aside-bg-color;

      .el-menu-item,
      .el-sub-menu__title {
        color: $menu-text-color;
        .el-icon {
          color: $menu-text-color;
        }
      }

      .el-menu-item:hover,
      .el-sub-menu__title:hover {
        background-color: $menu-active-bg;
      }

      .el-menu-item.is-active {
        background-color: $menu-active-bg;
        color: $menu-active-text;
        .el-icon {
          color: $menu-active-text;
        }
      }
    }

    .collapse-toggle-wrapper {
      margin-top: auto;
      padding-bottom: 20px;
      .collapse-button {
        background-color: transparent;
        border: 1px solid #263238;
        color: $collapse-btn-color;
        &:hover {
          border-color: $collapse-btn-hover;
          color: $collapse-btn-hover;
        }
      }
    }
  }

  .el-main {
    padding: 15px;
    z-index: 0;
    color: #eceff1;
    height: calc(100vh - 30px); // 减去 footer 高度
    display: flex;
    flex-direction: column;
    // border-radius: 16px; // 新增圆角
  }

  .el-footer {
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 14px;
    color: #78909c;
    height: 30px;
  }
}
.main-container {
  background-image: url('@/assets/imgs/bg.jpg'); // Vite 别名
  background-size: cover;
  background-position: center;
  position: relative;
  z-index: 1; // 内容在背景上层
}
</style>