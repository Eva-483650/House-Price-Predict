import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      component: () => import('@/views/layout/LayoutView.vue'),
      redirect: { name: 'Home' },
      children: [
        {
          path: '/home',
          name: 'Home',
          component: () => import('@/views/HomeView.vue'),
        },
        {
          path: '/analysis',
          name: 'Analysis',
          // 使用路由懒加载，只有当用户访问该页面时才会加载
          component: () => import('../views/AnalysisView.vue'), // 对应你的“分析页面：数据探索”
        },
        {
          path: '/predict',
          name: 'Predict',
          // 使用路由懒加载
          component: () => import('../views/PredictView.vue'), // 对应你的“预测页面：房价预测”
        },
      ],
    },
    {
      path: '/test',
      component: () => import('@/views/test.vue'),
    },
     {
      path: '/test2',
      component: () => import('@/views/test2.vue'),
    },
  ],
})

export default router
