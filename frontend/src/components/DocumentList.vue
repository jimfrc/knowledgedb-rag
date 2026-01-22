<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const documents = ref([])
const loading = ref(true)
const message = ref('')
const messageType = ref('') // 'success' or 'error'

// 获取文档列表
const fetchDocuments = async () => {
  loading.value = true
  try {
    const response = await axios.get('http://localhost:8000/api/documents/list')
    documents.value = response.data.documents
    if (documents.value.length === 0) {
      showMessage('暂无上传的文档', 'error')
    } else {
      message.value = ''
    }
  } catch (error) {
    console.error('获取文档列表失败:', error)
    showMessage('获取文档列表失败: ' + (error.response?.data?.detail || error.message), 'error')
  } finally {
    loading.value = false
  }
}

// 删除文档
const deleteDocument = async (filePath) => {
  if (!confirm(`确定要删除文件 "${filePath}" 吗？`)) {
    return
  }
  
  try {
    // 对文件路径进行URL编码，确保特殊字符正确处理
    await axios.delete(`http://localhost:8000/api/documents/delete/${encodeURIComponent(filePath)}`)
    showMessage('文件删除成功！', 'success')
    // 重新获取文档列表
    fetchDocuments()
  } catch (error) {
    console.error('删除文档失败:', error)
    showMessage('删除文档失败: ' + (error.response?.data?.detail || error.message), 'error')
  }
}

// 格式化文件大小
const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 Bytes'
  const k = 1024
  const sizes = ['Bytes', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

// 获取文件类型
const getFileType = (filename) => {
  if (filename.endsWith('.pdf')) return 'PDF'
  if (filename.endsWith('.md')) return 'Markdown'
  return '未知'
}

// 显示消息
const showMessage = (msg, type) => {
  message.value = msg
  messageType.value = type
}

// 组件挂载时获取文档列表
onMounted(() => {
  fetchDocuments()
})
</script>

<template>
  <div class="document-list-container">
    <h2>文档列表</h2>
    
    <div v-if="loading" class="loading">
      <p>加载中...</p>
    </div>
    
    <div v-else-if="documents.length > 0" class="document-table">
      <table>
        <thead>
          <tr>
            <th>文件路径</th>
            <th>类型</th>
            <th>大小</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="doc in documents" :key="doc.path">
            <td class="filename">{{ doc.rel_path || doc.filename }}</td>
            <td>{{ getFileType(doc.filename) }}</td>
            <td>{{ formatFileSize(doc.size) }}</td>
            <td>
              <button 
                class="delete-btn" 
                @click="deleteDocument(doc.rel_path || doc.filename)"
              >
                删除
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    
    <div v-else class="empty">
      <p>暂无上传的文档</p>
    </div>
    
    <div v-if="message" :class="['message', messageType]">
      {{ message }}
    </div>
  </div>
</template>

<style scoped>
.document-list-container {
  max-width: 800px;
  margin: 0 auto;
}

h2 {
  color: #2c3e50;
  margin-bottom: 20px;
  text-align: center;
}

.loading, .empty {
  text-align: center;
  padding: 40px;
  color: #7f8c8d;
}

.document-table {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
  margin-bottom: 20px;
}

thead {
  background-color: #3498db;
  color: white;
}

th, td {
  padding: 12px;
  text-align: left;
  border-bottom: 1px solid #ddd;
}

th {
  font-weight: bold;
}

tr:hover {
  background-color: #f5f5f5;
}

.filename {
  font-weight: 500;
  color: #2c3e50;
}

.delete-btn {
  padding: 6px 12px;
  background-color: #e74c3c;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  transition: background-color 0.3s ease;
}

.delete-btn:hover {
  background-color: #c0392b;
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
