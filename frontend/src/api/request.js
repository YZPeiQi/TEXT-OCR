import axios from 'axios';

// 创建axios实例
const service = axios.create({
  baseURL: 'http://localhost:5000/api',  // 后端接口地址
  timeout: 60000  // 延长超时时间（LLM处理可能耗时）
});

// 请求拦截器
service.interceptors.request.use(
  (config) => {
    return config;
  },
  (error) => Promise.reject(error)
);

// 响应拦截器
service.interceptors.response.use(
  (response) => response.data,
  (error) => Promise.reject(error)
);

export default service;