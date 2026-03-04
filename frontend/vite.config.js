import { defineConfig } from 'vite';
import vue from '@vitejs/plugin-vue'; // 引入 Vue 插件

export default defineConfig({
  plugins: [vue()], // 启用 Vue 插件（核心！）
  server: {
    host: '0.0.0.0',
    port: 5173
  }
});