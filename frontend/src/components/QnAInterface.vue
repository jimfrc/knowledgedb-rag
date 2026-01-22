<script setup>
import { ref, computed, nextTick } from 'vue'
import axios from 'axios'

// 消息历史
const messages = ref([
  {
    role: 'assistant',
    content: '您好！我是智能问答助手，可以基于知识库中的文档回答您的问题。请随时向我提问。',
    sources: []
  }
])

// 输入内容
const inputMessage = ref('')
// 加载状态
const isLoading = ref(false)
// 打字效果相关
const typingMessage = ref(null)
const typingIndex = ref(0)
const typingInterval = ref(null)
// 答案选项
const answerOnly = ref(false)
// 聊天容器引用
const chatContainer = ref(null)

// 提交问题
const submitMessage = async () => {
  if (!inputMessage.value.trim()) return
  
  // 添加用户消息到历史
  const userMessage = {
    role: 'user',
    content: inputMessage.value
  }
  messages.value.push(userMessage)
  
  // 清空输入框
  const question = inputMessage.value
  inputMessage.value = ''
  
  // 滚动到底部
  scrollToBottom()
  
  // 显示AI正在输入
  isLoading.value = true
  
  try {
    const response = await axios.post('http://localhost:8000/api/knowledgebase/ask', {
      question: question,
      answer_only: answerOnly.value
    })
    
    // 获取答案
    let answer = ''
    let sources = []
    
    if (answerOnly.value) {
      answer = response.data
    } else {
      answer = response.data.answer
      sources = response.data.sources || []
    }
    
    // 添加AI回答到历史
    const assistantMessage = {
      role: 'assistant',
      content: answer,
      sources: sources
    }
    
    // 实现打字效果
    await typeMessage(assistantMessage)
  } catch (error) {
    console.error('提问失败:', error)
    
    // 添加错误消息
    const errorMessage = {
      role: 'assistant',
      content: '抱歉，我无法回答您的问题。请稍后再试。',
      error: true
    }
    messages.value.push(errorMessage)
    scrollToBottom()
  } finally {
    isLoading.value = false
  }
}

// 打字效果
const typeMessage = async (message) => {
  // 先添加一个空消息
  const tempMessage = {
    role: 'assistant',
    content: '',
    sources: message.sources,
    typing: true
  }
  const messageIndex = messages.value.length
  messages.value.push(tempMessage)
  scrollToBottom()
  
  // 模拟打字效果
  let currentContent = ''
  const fullContent = message.content
  const typingSpeed = 20 // 打字速度（毫秒/字符）
  
  for (let i = 0; i < fullContent.length; i++) {
    currentContent += fullContent[i]
    messages.value[messageIndex].content = currentContent
    
    // 每打几个字就滚动一次
    if (i % 10 === 0) {
      await nextTick()
      scrollToBottom()
    }
    
    // 等待一段时间
    await new Promise(resolve => setTimeout(resolve, typingSpeed))
  }
  
  // 完成打字
  messages.value[messageIndex].typing = false
  scrollToBottom()
}

// 滚动到底部
const scrollToBottom = () => {
  nextTick(() => {
    if (chatContainer.value) {
      chatContainer.value.scrollTop = chatContainer.value.scrollHeight
    }
  })
}

// 清空聊天历史
const clearChat = () => {
  messages.value = [
    {
      role: 'assistant',
      content: '您好！我是智能问答助手，可以基于知识库中的文档回答您的问题。请随时向我提问。',
      sources: []
    }
  ]
}

// 检查是否可以发送消息
const canSend = computed(() => {
  return inputMessage.value.trim() && !isLoading.value
})
</script>

<template>
  <div class="chat-container">
    <!-- 聊天头部 -->
    <div class="chat-header">
      <div class="header-left">
        <h2>智能问答</h2>
        <p>基于知识库进行智能问答</p>
      </div>
      <div class="header-right">
        <button class="clear-btn" @click="clearChat" :disabled="isLoading">
          清空聊天
        </button>
        <div class="options">
          <label class="checkbox-label">
            <input type="checkbox" v-model="answerOnly" />
            只显示答案
          </label>
        </div>
      </div>
    </div>
    
    <!-- 聊天内容区 -->
    <div class="chat-content" ref="chatContainer">
      <div 
        v-for="(message, index) in messages" 
        :key="index"
        :class="['message', message.role]"
      >
        <!-- 用户消息 -->
        <div v-if="message.role === 'user'" class="message-content">
          <div class="message-avatar">👤</div>
          <div class="message-body">
            <div class="message-text">{{ message.content }}</div>
          </div>
        </div>
        
        <!-- 助手消息 -->
        <div v-else-if="message.role === 'assistant'" class="message-content">
          <div class="message-avatar">🤖</div>
          <div class="message-body">
            <div class="message-text">{{ message.content }}</div>
            
            <!-- 参考来源 -->
            <div v-if="message.sources && message.sources.length > 0 && !answerOnly" class="message-sources">
              <div class="sources-title">参考来源：</div>
              <div class="sources-list">
                <span 
                  v-for="(source, idx) in [...new Set(message.sources)]" 
                  :key="idx"
                  class="source-tag"
                >
                  {{ source.split('/').pop() }}
                </span>
              </div>
            </div>
            
            <!-- 错误消息 -->
            <div v-if="message.error" class="error-message">
              {{ message.content }}
            </div>
          </div>
        </div>
      </div>
      
      <!-- 加载中 -->
      <div v-if="isLoading" class="loading-message">
        <div class="loading-avatar">🤖</div>
        <div class="loading-content">
          <div class="loading-text">
            <span>思考中</span>
            <span class="loading-dots">...</span>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 输入区域 -->
    <div class="chat-input-area">
      <textarea
        v-model="inputMessage"
        placeholder="请输入您的问题... (按 Enter 发送，Shift+Enter 换行)"
        @keydown.enter="$event.shiftKey || submitMessage()"
        :disabled="isLoading"
        class="input-textarea"
      ></textarea>
      <button
        @click="submitMessage"
        :disabled="!canSend"
        class="send-button"
      >
        <span class="send-icon">➤</span>
      </button>
    </div>
  </div>
</template>

<style scoped>
.chat-container {
  display: flex;
  flex-direction: column;
  height: 100%;
  width: 100%;
  background-color: #f8f9fa;
  border-radius: 16px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  overflow: hidden;
}

/* 聊天头部 */
.chat-header {
  padding: 24px 32px;
  background-color: #ffffff;
  border-bottom: 1px solid #e5e7eb;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-shrink: 0;
}

.header-left h2 {
  color: #111827;
  font-size: 24px;
  font-weight: 700;
  margin: 0 0 4px 0;
}

.header-left p {
  color: #6b7280;
  font-size: 14px;
  margin: 0;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.clear-btn {
  padding: 8px 16px;
  background-color: #f3f4f6;
  color: #4b5563;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.clear-btn:hover:not(:disabled) {
  background-color: #e5e7eb;
  color: #111827;
}

.clear-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.options {
  display: flex;
  align-items: center;
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #4b5563;
  font-size: 14px;
  cursor: pointer;
}

/* 聊天内容区 */
.chat-content {
  flex: 1;
  padding: 24px 32px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 20px;
  background-color: #f8f9fa;
}

/* 消息样式 */
.message {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.message-content {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  max-width: 80%;
}

/* 用户消息 */
.message.user {
  align-items: flex-end;
}

.message.user .message-content {
  flex-direction: row-reverse;
}

/* 助手消息 */
.message.assistant {
  align-items: flex-start;
}

/* 头像 */
.message-avatar {
  font-size: 20px;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  background-color: #f3f4f6;
  margin-top: 4px;
}

.message.user .message-avatar {
  background-color: #0066ff;
  color: white;
}

/* 消息内容 */
.message-body {
  flex: 1;
}

.message-text {
  padding: 16px;
  border-radius: 16px;
  line-height: 1.6;
  font-size: 15px;
  white-space: pre-wrap;
  word-break: break-word;
}

.message.user .message-text {
  background-color: #0066ff;
  color: white;
  border-bottom-right-radius: 4px;
}

.message.assistant .message-text {
  background-color: #ffffff;
  color: #111827;
  border: 1px solid #e5e7eb;
  border-bottom-left-radius: 4px;
}

/* 参考来源 */
.message-sources {
  margin-top: 12px;
  padding: 12px 16px;
  background-color: #f3f4f6;
  border-radius: 12px;
  font-size: 13px;
}

.sources-title {
  font-weight: 500;
  color: #4b5563;
  margin-bottom: 8px;
}

.sources-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.source-tag {
  padding: 4px 12px;
  background-color: #e5e7eb;
  color: #4b5563;
  border-radius: 12px;
  font-size: 12px;
}

/* 错误消息 */
.error-message {
  padding: 12px 16px;
  background-color: #fee2e2;
  color: #dc2626;
  border-radius: 12px;
  margin-top: 8px;
  font-size: 14px;
}

/* 加载中消息 */
.loading-message {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  max-width: 80%;
}

.loading-avatar {
  font-size: 20px;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  background-color: #f3f4f6;
  margin-top: 4px;
}

.loading-content {
  flex: 1;
}

.loading-text {
  padding: 16px;
  background-color: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 16px;
  border-bottom-left-radius: 4px;
  color: #4b5563;
  font-size: 15px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.loading-dots {
  animation: loadingDots 1.5s infinite;
}

@keyframes loadingDots {
  0%, 20% {
    content: '';
  }
  40% {
    content: '.';
  }
  60% {
    content: '..';
  }
  80%, 100% {
    content: '...';
  }
}

/* 输入区域 */
.chat-input-area {
  padding: 24px 32px;
  background-color: #ffffff;
  border-top: 1px solid #e5e7eb;
  display: flex;
  align-items: flex-end;
  gap: 12px;
  flex-shrink: 0;
}

.input-textarea {
  flex: 1;
  min-height: 80px;
  max-height: 200px;
  padding: 16px;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  font-size: 15px;
  resize: none;
  font-family: inherit;
  transition: all 0.2s ease;
  background-color: #f9fafb;
}

.input-textarea:focus {
  outline: none;
  border-color: #0066ff;
  box-shadow: 0 0 0 3px rgba(0, 102, 255, 0.1);
  background-color: #ffffff;
}

.input-textarea:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.send-button {
  width: 48px;
  height: 48px;
  border: none;
  border-radius: 50%;
  background-color: #0066ff;
  color: white;
  font-size: 18px;
  cursor: pointer;
  transition: all 0.2s ease;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.send-button:hover:not(:disabled) {
  background-color: #0052cc;
  transform: scale(1.05);
}

.send-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  transform: none;
}

.send-icon {
  transform: rotate(45deg);
}

/* 滚动条样式 */
.chat-content::-webkit-scrollbar {
  width: 8px;
}

.chat-content::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 4px;
}

.chat-content::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 4px;
}

.chat-content::-webkit-scrollbar-thumb:hover {
  background: #a1a1a1;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .chat-header {
    padding: 20px 24px;
    flex-direction: column;
    align-items: flex-start;
    gap: 16px;
  }
  
  .header-right {
    width: 100%;
    justify-content: space-between;
  }
  
  .chat-content {
    padding: 20px 24px;
    gap: 16px;
  }
  
  .message-content {
    max-width: 90%;
  }
  
  .chat-input-area {
    padding: 20px 24px;
  }
  
  .input-textarea {
    min-height: 60px;
    max-height: 150px;
  }
}

@media (max-width: 480px) {
  .chat-header h2 {
    font-size: 20px;
  }
  
  .chat-content {
    padding: 16px 20px;
    gap: 12px;
  }
  
  .message-text {
    padding: 12px;
    font-size: 14px;
  }
  
  .chat-input-area {
    padding: 16px 20px;
  }
  
  .input-textarea {
    min-height: 50px;
    max-height: 120px;
    font-size: 14px;
  }
}
</style>
