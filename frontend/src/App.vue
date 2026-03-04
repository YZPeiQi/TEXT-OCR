<template>
  <div class="app-container">
    <div class="bg-glow"></div>
    <aside class="sidebar">
      <div class="brand">
        <div class="brand-icon"><el-icon><Monitor /></el-icon></div>
        <div class="brand-info">
          <h1>PDF摘要引录提取</h1>
          <span>PDF 提取</span>
        </div>
      </div>

      <div class="control-groups">
        <div class="control-card">
          <div class="card-label"><el-icon><Lock /></el-icon><span>AI 配置</span></div>
          
          <el-select v-model="selectedProvider" class="premium-select" @change="updateDefaults">
            <el-option label="DeepSeek" value="deepseek" />
            <el-option label="通义千问" value="qwen" />
            <el-option label="OpenAI" value="openai" />
            <el-option label="自定义" value="custom" />
          </el-select>

          <el-input v-if="selectedProvider === 'custom'" v-model="baseUrl" placeholder="Base URL" class="premium-input mini-margin" />
          <el-input v-model="modelName" placeholder="模型名称" class="premium-input mini-margin" />
          
          <el-input v-model="apiKey" type="password" placeholder="API Key" show-password class="premium-input mini-margin">
            <template #prefix><el-icon><Key /></el-icon></template>
          </el-input>
        </div>

        <div class="control-card">
          <div class="card-label"><el-icon><Document /></el-icon><span>上传 PDF</span></div>
          <el-upload class="premium-uploader" drag action="" :auto-upload="false" :on-change="handleFileChange" :file-list="fileList" accept=".pdf" :limit="1">
            <el-icon class="upload-icon"><UploadFilled /></el-icon>
            <div class="upload-text">拖拽或点击上传</div>
          </el-upload>
          <div v-if="fileList.length" class="selected-file"><el-icon><CircleCheck /></el-icon><span>{{ fileList[0].name }}</span></div>
        </div>

        <el-button class="run-button" :loading="isExtracting" @click="handleExtract">
          {{ isExtracting ? '分析中...' : '开始提取' }}
        </el-button>
      </div>
    </aside>

    <main class="content-view">
      <div v-if="!extractResult && !isExtracting" class="empty-placeholder">
        <div class="placeholder-content">
          <el-icon class="pulse-icon"><Compass /></el-icon>
          <h2>等待任务指令</h2>
          <p>请选择模型并载入 PDF 文献</p>
        </div>
      </div>

      <div v-if="isExtracting" class="analysis-loading">
        <div class="scanner"></div>
        <div class="loading-text"><h2>AI 深度分析中</h2><p>正在跨模型协同解析...</p></div>
      </div>

      <div v-if="extractResult" class="results-container">
        <div class="results-header">
          <div class="header-left"><h2>分析报告</h2><p>Model: {{ modelName }}</p></div>
          <el-button type="primary" icon="Download" @click="handleDownload">导出结果</el-button>
        </div>

        <div class="results-grid">
          <section class="analysis-card full-span">
            <div class="section-tag">AI SUMMARY</div>
            <div class="analysis-content">
              <div class="info-block">
                <h3><el-icon><CollectionTag /></el-icon> 结构化摘要</h3>
                <div class="text-area">{{ extractResult.abstract }}</div>
              </div>
              <el-divider direction="vertical" />
              <div class="info-block">
                <h3><el-icon><Notebook /></el-icon> 结构化引言</h3>
                <div class="text-area">{{ extractResult.introduction }}</div>
              </div>
            </div>
          </section>

          <section class="analysis-card">
            <div class="section-tag">RAW ABSTRACT</div>
            <div class="raw-content">{{ extractResult.abstract_raw }}</div>
          </section>

          <section class="analysis-card">
            <div class="section-tag">RAW INTRODUCTION</div>
            <div class="raw-content">{{ extractResult.introduction_raw }}</div>
          </section>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { Monitor, Lock, Key, Document, UploadFilled, CircleCheck, Compass, CollectionTag, Notebook, Download } from '@element-plus/icons-vue';
import axios from 'axios';
import { ElMessage } from 'element-plus';

const fileList = ref([]);
const apiKey = ref('');
const selectedProvider = ref('deepseek');
const baseUrl = ref('https://api.deepseek.com/v1');
const modelName = ref('deepseek-chat');
const isExtracting = ref(false);
const extractResult = ref(null);

const providerConfigs = {
  deepseek: { url: 'https://api.deepseek.com/v1', model: 'deepseek-chat' },
  qwen: { url: 'https://dashscope.aliyuncs.com/compatible-mode/v1', model: 'qwen-plus' },
  openai: { url: 'https://api.openai.com/v1', model: 'gpt-4' },
  custom: { url: '', model: '' }
};

const updateDefaults = () => {
  const config = providerConfigs[selectedProvider.value];
  baseUrl.value = config.url;
  modelName.value = config.model;
};

const handleFileChange = (file) => {
  fileList.value = [file];
  extractResult.value = null;
};

const handleExtract = async () => {
  if (!apiKey.value) return ElMessage.warning('请输入 API Key');
  if (!fileList.value.length) return ElMessage.warning('请上传 PDF');

  isExtracting.value = true;
  extractResult.value = null;

  try {
    const formData = new FormData();
    formData.append('file', fileList.value[0].raw);
    formData.append('api_key', apiKey.value);
    formData.append('base_url', baseUrl.value);
    formData.append('model_name', modelName.value);

    const res = await axios.post('http://127.0.0.1:5000/api/extract', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 180000
    });

    if (res.data.code === 200) {
      extractResult.value = res.data.data;
      ElMessage.success('分析成功');
    } else {
      ElMessage.error(res.data.msg);
    }
  } catch (err) {
    ElMessage.error('连接失败，请检查后端');
  } finally {
    isExtracting.value = false;
  }
};

const handleDownload = () => {
  const content = `[摘要]\n${extractResult.value.abstract}\n\n[引言]\n${extractResult.value.introduction}`;
  const blob = new Blob([content], { type: 'text/plain' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = `Report_${Date.now()}.txt`;
  a.click();
};
</script>

<style>
/* 这里保留你之前喜欢的高级深色样式 */
:root {
  --bg-color: #09090b;
  --panel-bg: rgba(24, 24, 27, 0.8);
  --accent-color: #06b6d4;
  --text-primary: #fafafa;
  --text-secondary: #a1a1aa;
  --border-color: rgba(63, 63, 70, 0.5);
}

body {
  background-color: var(--bg-color);
  color: var(--text-primary);
  font-family: 'Inter', sans-serif;
  margin: 0;
  overflow: hidden;
}

.app-container { display: flex; height: 100vh; position: relative; }
.bg-glow { position: absolute; top: -10%; left: 20%; width: 600px; height: 600px; background: radial-gradient(circle, rgba(6, 182, 212, 0.05) 0%, transparent 70%); z-index: 0; pointer-events: none; }
.sidebar { width: 340px; background: var(--panel-bg); backdrop-filter: blur(20px); border-right: 1px solid var(--border-color); padding: 40px 30px; display: flex; flex-direction: column; z-index: 10; }
.brand { display: flex; align-items: center; gap: 15px; margin-bottom: 50px; }
.brand-icon { font-size: 28px; color: var(--accent-color); background: rgba(6, 182, 212, 0.1); padding: 10px; border-radius: 12px; }
.brand-info h1 { font-size: 20px; margin: 0; }
.control-groups { display: flex; flex-direction: column; gap: 30px; }
.control-card .card-label { display: flex; align-items: center; gap: 8px; font-size: 12px; color: var(--text-secondary); margin-bottom: 12px; }
.mini-margin { margin-top: 10px; }

/* 样式优化 */
.premium-select { width: 100%; }
.premium-select .el-input__wrapper { background-color: rgba(0, 0, 0, 0.3) !important; border: 1px solid var(--border-color) !important; box-shadow: none !important; border-radius: 10px !important; }
.premium-input .el-input__wrapper { background-color: rgba(0, 0, 0, 0.3) !important; border: 1px solid var(--border-color) !important; box-shadow: none !important; padding: 8px 15px !important; border-radius: 10px !important; }
.premium-input .el-input__inner { color: var(--text-primary) !important; }

.premium-uploader .el-upload-dragger { background: rgba(0, 0, 0, 0.2) !important; border: 1px dashed var(--border-color) !important; border-radius: 12px !important; height: 100px !important; display: flex; align-items: center; justify-content: center; }
.upload-icon { font-size: 24px; color: var(--text-secondary); margin-right: 10px; }
.upload-text { font-size: 12px; color: var(--text-secondary); }

.run-button { margin-top: 20px; height: 50px; background: var(--accent-color) !important; border: none !important; color: black !important; font-weight: 700 !important; border-radius: 12px !important; box-shadow: 0 10px 20px rgba(6, 182, 212, 0.15); }

.content-view { flex: 1; padding: 60px; overflow-y: auto; z-index: 1; }
.empty-placeholder { height: 100%; display: flex; align-items: center; justify-content: center; text-align: center; }
.pulse-icon { font-size: 64px; color: var(--border-color); animation: float 3s ease-in-out infinite; }
@keyframes float { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-20px); } }

.results-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }
.analysis-card { background: var(--panel-bg); border: 1px solid var(--border-color); border-radius: 16px; padding: 30px; position: relative; }
.full-span { grid-column: span 2; }
.section-tag { position: absolute; top: 0; right: 20px; background: var(--border-color); color: var(--text-secondary); font-size: 10px; padding: 4px 10px; border-radius: 0 0 8px 8px; }
.analysis-content { display: flex; gap: 40px; }
.info-block { flex: 1; }
.info-block h3 { font-size: 15px; display: flex; align-items: center; gap: 10px; color: var(--accent-color); }
.text-area { font-size: 15px; line-height: 1.8; color: #d4d4d8; }
.raw-content { font-family: monospace; font-size: 12px; color: var(--text-secondary); max-height: 150px; overflow-y: auto; }

.analysis-loading { height: 100%; display: flex; flex-direction: column; align-items: center; justify-content: center; }
.scanner { width: 200px; height: 2px; background: var(--accent-color); box-shadow: 0 0 20px var(--accent-color); animation: scan 2s ease-in-out infinite; margin-bottom: 40px; }
@keyframes scan { 0%, 100% { transform: translateY(-50px); opacity: 0.1; } 50% { transform: translateY(50px); opacity: 1; } }
</style>