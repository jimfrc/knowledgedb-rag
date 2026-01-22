<script setup>
import { ref } from 'vue'
import axios from 'axios'

const files = ref([])
const uploading = ref(false)
const message = ref('')
const messageType = ref('') // 'success' or 'error'

// 处理文件选择
const handleFileChange = (event) => {
  files.value = Array.from(event.target.files)
  message.value = ''
}

// 处理文件上传
const handleUpload = async () => {
  if (files.value.length === 0) {
    showMessage('请选择文件', 'error')
    return
  }
  
  // 检查文件类型
  for (const file of files.value) {
    if (!file.name.endsWith('.pdf') && !file.name.endsWith('.md')) {
      showMessage(`文件 ${file.name} 不是支持的格式，只支持PDF和Markdown文件`, 'error')
      return
    }
  }
  
  uploading.value = true
  message.value = ''
  
  try {
    let successCount = 0
    let failedCount = 0
    
    // 逐个上传文件
    for (const file of files.value) {
      const formData = new FormData()
      formData.append('file', file)
      
      try {
        await axios.post('http://localhost:8000/api/documents/upload', formData, {
          headers: {
            'Content-Type': 'multipart/form-data'
          }
        })
        successCount++
      } catch (error) {
        console.error(`上传文件 ${file.name} 失败:`, error)
        failedCount++
      }
    }
    
    // 显示上传结果
    if (successCount > 0) {
      showMessage(`文件上传成功！共上传了 ${successCount} 个文件${failedCount > 0 ? `，${failedCount} 个文件上传失败` : ''}。`, 'success')
    } else {
      showMessage(`所有文件上传失败`, 'error')
    }
    
    // 清空文件选择
    files.value = []
    document.getElementById('file-input').value = ''
  } catch (error) {
    console.error('上传失败:', error)
    showMessage('文件上传失败: ' + (error.response?.data?.detail || error.message), 'error')
  } finally {
    uploading.value = false
  }
}

// 显示消息
const showMessage = (msg, type) => {
  message.value = msg
  messageType.value = type
}
</script>

<template>
  <div class="upload-container">
    <h2>上传文档</h2>
    <p>支持PDF和Markdown格式文件</p>
    
    <div class="upload-area">
      <input 
        type="file" 
        id="file-input" 
        accept=".pdf,.md" 
        @change="handleFileChange"
        class="file-input"
        multiple
      />
      <label for="file-input" class="file-label">
        <span v-if="files.length === 0">点击选择文件或拖拽文件到此处</span>
        <span v-else class="selected-file">
          已选择 {{ files.length }} 个文件:
          <ul class="file-list-preview">
            <li v-for="(file, index) in files" :key="index">
              {{ file.name }}
            </li>
          </ul>
        </span>
      </label>
    </div>
    
    <button 
      class="upload-btn" 
      @click="handleUpload"
      :disabled="uploading || files.length === 0"
    >
      {{ uploading ? '上传中...' : '上传文件' }}
    </button>
    
    <div v-if="message" :class="['message', messageType]">
      {{ message }}
    </div>
  </div>
</template>

<style scoped>
.upload-container {
  max-width: 600px;
  margin: 0 auto;
}

h2 {
  color: #2c3e50;
  margin-bottom: 20px;
  text-align: center;
}

p {
  color: #666;
  text-align: center;
  margin-bottom: 30px;
}

.upload-area {
  border: 2px dashed #3498db;
  border-radius: 8px;
  padding: 40px;
  text-align: center;
  margin-bottom: 20px;
  transition: all 0.3s ease;
}

.upload-area:hover {
  border-color: #2980b9;
  background-color: #f8f9fa;
}

.file-input {
  display: none;
}

.file-label {
  display: block;
  cursor: pointer;
  color: #3498db;
  font-size: 16px;
}

.selected-file {
  color: #27ae60;
  font-weight: bold;
}

.file-list-preview {
  margin: 10px 0 0 20px;
  padding: 0;
  text-align: left;
  max-height: 150px;
  overflow-y: auto;
}

.file-list-preview li {
  color: #2c3e50;
  font-size: 14px;
  margin-bottom: 5px;
  word-break: break-all;
}

.upload-btn {
  display: block;
  width: 200px;
  margin: 0 auto;
  padding: 12px;
  background-color: #3498db;
  color: white;
  border: none;
  border-radius: 4px;
  font-size: 16px;
  cursor: pointer;
  transition: background-color 0.3s ease;
}

.upload-btn:hover:not(:disabled) {
  background-color: #2980b9;
}

.upload-btn:disabled {
  background-color: #bdc3c7;
  cursor: not-allowed;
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
