<script setup>
import { ref } from 'vue'
import UploadComponent from './components/UploadComponent.vue'
import DocumentList from './components/DocumentList.vue'
import KnowledgeBaseBuilder from './components/KnowledgeBaseBuilder.vue'
import QnAInterface from './components/QnAInterface.vue'

// 当前激活的标签
const activeTab = ref('upload')
</script>

<template>
  <div class="app-container">
    <!-- 左侧导航栏 -->
    <aside class="sidebar">
      <div class="sidebar-header">
        <div class="logo">
          <div class="logo-icon">🧠</div>
          <h2>知识管理系统</h2>
        </div>
      </div>
      <nav class="sidebar-nav">
        <button 
          :class="['nav-btn', { active: activeTab === 'upload' }]" 
          @click="activeTab = 'upload'"
        >
          <span class="nav-icon">📁</span>
          <span class="nav-text">上传文档</span>
        </button>
        <button 
          :class="['nav-btn', { active: activeTab === 'documents' }]" 
          @click="activeTab = 'documents'"
        >
          <span class="nav-icon">📋</span>
          <span class="nav-text">文档管理</span>
        </button>
        <button 
          :class="['nav-btn', { active: activeTab === 'build' }]" 
          @click="activeTab = 'build'"
        >
          <span class="nav-icon">🏗️</span>
          <span class="nav-text">构建知识库</span>
        </button>
        <button 
          :class="['nav-btn', { active: activeTab === 'qa' }]" 
          @click="activeTab = 'qa'"
        >
          <span class="nav-icon">💬</span>
          <span class="nav-text">问答系统</span>
        </button>
      </nav>
      <div class="sidebar-footer">
        <div class="user-info">
          <span class="user-avatar">👤</span>
          <span class="user-name">用户</span>
        </div>
      </div>
    </aside>
    
    <!-- 右侧内容区 -->
    <main class="content">
      <div class="content-header">
        <div class="header-right">
          <div class="search-box">
            <input type="text" placeholder="搜索..." class="search-input">
            <span class="search-icon">🔍</span>
          </div>
        </div>
      </div>
      <div class="content-body">
        <div v-if="activeTab === 'upload'" class="tab-content">
          <UploadComponent />
        </div>
        <div v-else-if="activeTab === 'documents'" class="tab-content">
          <DocumentList />
        </div>
        <div v-else-if="activeTab === 'build'" class="tab-content">
          <KnowledgeBaseBuilder />
        </div>
        <div v-else-if="activeTab === 'qa'" class="tab-content">
          <QnAInterface />
        </div>
      </div>
    </main>
  </div>
</template>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html, body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif;
  background-color: #f8f9fa;
  color: #333;
  height: 100%;
  width: 100%;
  overflow: hidden;
}

#app {
  height: 100%;
  width: 100%;
}

.app-container {
  display: flex;
  height: 100%;
  width: 100%;
  min-height: 100vh;
}

/* 左侧导航栏 */
.sidebar {
  width: 260px;
  background-color: #ffffff;
  border-right: 1px solid #e5e7eb;
  box-shadow: 0 0 10px rgba(0, 0, 0, 0.05);
  display: flex;
  flex-direction: column;
  height: 100%;
  position: fixed;
  left: 0;
  top: 0;
  bottom: 0;
  z-index: 100;
  transition: all 0.3s ease;
}

.sidebar-header {
  padding: 24px;
  border-bottom: 1px solid #f3f4f6;
  background: linear-gradient(135deg, #0066ff 0%, #0047b3 100%);
}

.logo {
  display: flex;
  align-items: center;
  gap: 12px;
}

.logo-icon {
  font-size: 24px;
  background-color: rgba(255, 255, 255, 0.2);
  width: 40px;
  height: 40px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  backdrop-filter: blur(10px);
}

.sidebar-header h2 {
  color: #ffffff;
  font-size: 18px;
  font-weight: 600;
  margin: 0;
}

.sidebar-nav {
  flex: 1;
  padding: 16px 0;
  overflow-y: auto;
}

.nav-btn {
  display: flex;
  align-items: center;
  width: 100%;
  padding: 14px 24px;
  border: none;
  background-color: transparent;
  color: #4b5563;
  text-align: left;
  cursor: pointer;
  transition: all 0.2s ease;
  font-size: 14px;
  font-weight: 500;
  border-radius: 0 12px 12px 0;
  margin-bottom: 4px;
  position: relative;
  overflow: hidden;
}

.nav-btn:hover {
  background-color: #f0f7ff;
  color: #0066ff;
  transform: translateX(4px);
}

.nav-btn.active {
  background-color: #e0f0ff;
  color: #0066ff;
  font-weight: 600;
}

.nav-btn.active::before {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 4px;
  background-color: #0066ff;
  border-radius: 0 2px 2px 0;
}

.nav-icon {
  margin-right: 16px;
  font-size: 18px;
  width: 24px;
  text-align: center;
}

.nav-text {
  flex: 1;
}

.sidebar-footer {
  padding: 20px 24px;
  border-top: 1px solid #f3f4f6;
  background-color: #f9fafb;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.user-avatar {
  font-size: 20px;
  background-color: #e5e7eb;
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.user-name {
  font-size: 14px;
  font-weight: 500;
  color: #4b5563;
}

/* 右侧内容区 */
.content {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  margin-left: 260px;
  height: 100%;
  background-color: #f8f9fa;
}

.content-header {
  padding: 24px 32px;
  background-color: #ffffff;
  border-bottom: 1px solid #e5e7eb;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.02);
  flex-shrink: 0;
  display: flex;
  justify-content: flex-end;
  align-items: center;
}

.header-left {
  flex: 1;
}

.header-left h1 {
  color: #111827;
  font-size: 28px;
  font-weight: 700;
  margin: 0 0 8px 0;
  line-height: 1.2;
}

.header-desc {
  color: #6b7280;
  font-size: 14px;
  margin: 0;
  line-height: 1.5;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.search-box {
  position: relative;
  display: flex;
  align-items: center;
}

.search-input {
  padding: 10px 16px 10px 40px;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  font-size: 14px;
  width: 240px;
  transition: all 0.2s ease;
  background-color: #f9fafb;
}

.search-input:focus {
  outline: none;
  border-color: #0066ff;
  box-shadow: 0 0 0 3px rgba(0, 102, 255, 0.1);
  background-color: #ffffff;
}

.search-icon {
  position: absolute;
  left: 14px;
  color: #9ca3af;
  font-size: 14px;
}

.content-body {
  flex: 1;
  padding: 24px 32px;
  overflow-y: auto;
  background-color: #f8f9fa;
  display: flex;
  flex-direction: column;
}

.tab-content {
  background-color: white;
  border-radius: 16px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  padding: 32px;
  flex: 1;
  min-height: 100%;
  width: 100%;
  transition: all 0.3s ease;
}

/* 响应式设计 */
@media (max-width: 1024px) {
  .sidebar {
    width: 240px;
  }
  
  .content {
    margin-left: 240px;
  }
  
  .content-header {
    padding: 24px 24px 20px;
  }
  
  .header-left h1 {
    font-size: 24px;
  }
  
  .content-body {
    padding: 20px 24px;
  }
  
  .tab-content {
    padding: 24px;
  }
}

@media (max-width: 768px) {
  .sidebar {
    width: 200px;
  }
  
  .content {
    margin-left: 200px;
  }
  
  .sidebar-header {
    padding: 20px;
  }
  
  .logo h2 {
    font-size: 16px;
  }
  
  .nav-btn {
    padding: 12px 20px;
    font-size: 13px;
  }
  
  .nav-icon {
    font-size: 16px;
    margin-right: 12px;
  }
  
  .content-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 16px;
  }
  
  .header-right {
    width: 100%;
  }
  
  .search-input {
    width: 100%;
  }
}

@media (max-width: 480px) {
  .sidebar {
    width: 180px;
  }
  
  .content {
    margin-left: 180px;
  }
  
  .logo h2 {
    font-size: 14px;
  }
  
  .nav-text {
    font-size: 12px;
  }
  
  .header-left h1 {
    font-size: 20px;
  }
  
  .content-body {
    padding: 16px;
  }
  
  .tab-content {
    padding: 20px;
  }
}

/* 滚动条样式 */
::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 4px;
}

::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
  background: #a1a1a1;
}

/* 动画效果 */
@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.tab-content {
  animation: fadeIn 0.3s ease;
}

/* 按钮点击效果 */
.nav-btn:active {
  transform: scale(0.98);
}
</style>
