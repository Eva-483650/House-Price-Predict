import axios from 'axios'

// 使用环境变量自动设置 baseURL
const service = axios.create({
    baseURL: import.meta.env.VITE_APP_API_BASE || 'http://localhost:5174',
    timeout: 5000
})

export default service
