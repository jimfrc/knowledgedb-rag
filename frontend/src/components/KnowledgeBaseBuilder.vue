<script setup>
import { ref } from 'vue'
import axios from 'axios'

const building = ref(false)
const message = ref('')
const messageType = ref('') // 'success' or 'error'
const embeddingOption = ref('api') // 'api' or 'local'

// 构建知识库
const buildKnowledgeBase = async () => {
  building.value = true
  message.value = ''
  
  try {
    const response = await axios.post('http://localhost:8000/api/knowledgebase/build', {
      incremental: false,
      embedding_option: embeddingOption.value
    })
    showMessage(`知识库构建成功！共处理了 ${response.data.documents_count} 个文档。`, 'success')
  } catch (error) {
    console.error('构建知识库失败:', error)
    showMessage('构建知识库失败: ' + (error.response?.data?.detail || error.message), 'error')
  } finally {
    building.value = false
  }
}

// 显示消息
const showMessage = (msg, type) => {
  message.value = msg
  messageType.value = type
}
</script>

<template>
  <div class="builder-container">
    <h2>构建知识库</h2>
    <p>将已上传的文档转换为向量存储，以便进行问答</p>
    
    <div class="builder-content">
      <div class="info-box">
        <h3>构建说明</h3>
        <ul>
          <li>系统将处理所有已上传的PDF和Markdown文件</li>
          <li>PDF文件将自动检测是否需要OCR处理</li>
          <li>处理后的文本将被分割并转换为向量</li>
          <li>向量将存储在Chroma数据库中</li>
        </ul>
        
        <div class="embedding-option">
          <h3>Embedding选项</h3>
          <div class="option-group">
            <label>
              <input 
                type="radio" 
                value="api" 
                v-model="embeddingOption"
              >
              <span>使用API</span>
              <small>使用阿里云百炼API，速度快，效果好</small>
            </label>
            <label>
              <input 
                type="radio" 
                value="local" 
                v-model="embeddingOption"
              >
              <span>使用本地模型</span>
              <small>使用本地qwen3-embedding-0.6B模型，首次需联网</small>
            </label>
          </div>
        </div>
      </div>
      
      <div class="action-box">
        <button 
          class="build-btn" 
          @click="buildKnowledgeBase"
          :disabled="building"
        >
          {{ building ? '构建中...' : '开始构建' }}
        </button>
        
        <div v-if="building" class="progress">
          <div class="progress-bar"></div>
          <p>正在处理文档，请稍候...</p>
        </div>
      </div>
    </div>
    
    <div v-if="message" :class="['message', messageType]">
      {{ message }}
    </div>
  </div>
</template>

<style scoped>
.builder-container {
  max-width: 800px;
  margin: 0 auto;
}

h2 {
  color: #2c3e50;
  margin-bottom: 20px;
  text-align: center;
}

.builder-container p {
  color: #666;
  text-align: center;
  margin-bottom: 30px;
}

.builder-content {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 30px;
  margin-bottom: 20px;
}

@media (max-width: 768px) {
  .builder-content {
    grid-template-columns: 1fr;
  }
}

.info-box {
  background-color: #f8f9fa;
  padding: 20px;
  border-radius: 8px;
  border-left: 4px solid #3498db;
}

.info-box h3 {
  color: #2c3e50;
  margin-bottom: 15px;
  font-size: 18px;
}

.info-box ul {
  list-style-type: disc;
  padding-left: 20px;
  color: #555;
}

.info-box li {
  margin-bottom: 8px;
  line-height: 1.6;
}

.embedding-option {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #e0e0e0;
}

.embedding-option h3 {
  color: #2c3e50;
  margin-bottom: 15px;
  font-size: 16px;
}

.option-group {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.option-group label {
  display: flex;
  flex-direction: column;
  gap: 4px;
  cursor: pointer;
  padding: 10px;
  border-radius: 4px;
  transition: background-color 0.2s ease;
}

.option-group label:hover {
  background-color: #f5f5f5;
}

.option-group input[type="radio"] {
  margin-right: 8px;
}

.option-group span {
  font-weight: 500;
  color: #333;
}

.option-group small {
  color: #7f8c8d;
  font-size: 12px;
  margin-left: 20px;
}

.action-box {
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
}

.build-btn {
  padding: 15px 30px;
  background-color: #27ae60;
  color: white;
  border: none;
  border-radius: 4px;
  font-size: 18px;
  cursor: pointer;
  transition: background-color 0.3s ease;
  margin-bottom: 20px;
}

.build-btn:hover:not(:disabled) {
  background-color: #229954;
}

.build-btn:disabled {
  background-color: #bdc3c7;
  cursor: not-allowed;
}

.progress {
  width: 100%;
  max-width: 300px;
}

.progress-bar {
  width: 100%;
  height: 8px;
  background-color: #ecf0f1;
  border-radius: 4px;
  overflow: hidden;
  margin-bottom: 10px;
}

.progress-bar::after {
  content: '';
  display: block;
  width: 100%;
  height: 100%;
  background-color: #3498db;
  animation: progress 2s infinite;
}

@keyframes progress {
  0% { transform: translateX(-100%); }
  100% { transform: translateX(100%); }
}

.progress p {
  text-align: center;
  color: #7f8c8d;
  margin: 0;
}

.message {
  margin-top: 20px;
  padding: 10px;
  border-radius: 4px;
  text-align: center;
  font-weight: bold;
}

.message.success {
  background-color: #d4edda;
  color: #155724;
  border: 1px solid #c3e6cb;
}

.message.error {
  background-color: #f8d7da;
  color: #721c24;
  border: 1px solid #f5c6cb;
}
</style>
