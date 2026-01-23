# 知识管理系统技术文档
## 1. 项目概述
本项目是一个基于RAG（Retrieval-Augmented Generation）技术的知识管理系统，旨在帮助用户上传文档、构建知识库并进行智能问答。系统采用前后端分离架构，结合现代Web技术和AI技术，提供了直观、高效的知识管理解决方案。

### 1.1 主要功能
- 文档上传 ：支持PDF和Markdown格式文档的上传与管理
- 知识库构建 ：将上传的文档转换为可检索的知识库，支持本地和API两种embedding方式
- 智能问答 ：基于知识库进行智能问答，提供类似ChatGPT的交互界面
- 文档管理 ：管理已上传的文档，支持查看和删除操作
### 1.2 应用场景
- 企业内部知识库建设与管理
- 文档智能检索与问答
- 个人知识整理与查询
- 客服系统智能问答
## 2. 系统架构
### 2.1 技术栈
类别 技术/框架 版本 用途 前端 Vue 3 3.5.24 前端框架 前端 Vite 7.2.4 构建工具 前端 Axios 1.13.2 HTTP客户端 后端 Python 3.12.0 后端语言 后端 FastAPI - Web框架 后端 ChromaDB - 向量数据库 后端 Sentence-Transformers - 本地embedding模型 后端 OpenAI API - 可选的embedding API 后端 PyPDF2 - PDF文档处理 后端 Markdown - Markdown文档处理

### 2.2 系统架构图
<img width="1020" height="1473" alt="rag-llm架构" src="https://github.com/user-attachments/assets/937e296a-8805-44bb-a078-dbe70923dbbf" />

### 2.3 核心模块
模块 职责 文件位置 说明 文档上传模块 处理文件上传和存储 frontend/components/UploadComponent.vue 支持拖拽上传和点击上传 文档管理模块 管理已上传的文档 frontend/components/DocumentList.vue 显示文档列表，支持删除操作 知识库构建模块 构建和管理知识库 frontend/components/KnowledgeBaseBuilder.vue 支持增量构建和本地/API embedding选择 智能问答模块 基于知识库进行问答 frontend/components/QnAInterface.vue 类似ChatGPT的交互界面，支持消息历史和打字效果 后端API模块 提供RESTful API backend/main.py 处理前端请求，调用核心功能模块 知识库加载模块 加载和处理文档 src/kb/loader.py 解析文档，生成embedding，存储到向量数据库 问答处理模块 处理问答请求 src/kb/qa.py 生成问题embedding，搜索相关文档，构建提示词，生成回答

## 3. 核心功能实现
### 3.1 文档上传与处理
前端实现 ：

- 使用 UploadComponent.vue 实现文件上传功能
- 支持拖拽上传和点击上传两种方式
- 支持PDF和Markdown格式文件的上传
后端实现 ：

- 在 backend/main.py 中实现文件上传API
- 将上传的文件存储到 backend/uploads 目录
- 支持文件类型验证和大小限制
### 3.2 知识库构建
前端实现 ：

- 使用 KnowledgeBaseBuilder.vue 实现知识库构建功能
- 支持选择embedding方式：本地模型或API
- 支持增量构建选项
后端实现 ：

- 在 src/kb/loader.py 中实现知识库加载逻辑
- 支持PDF和Markdown文档的解析
- 实现文本分块和embedding生成
- 将向量和文本存储到ChromaDB向量数据库
embedding实现 ：

- 本地embedding：使用Sentence-Transformers库
- API embedding：使用OpenAI或其他第三方API
### 3.3 智能问答
前端实现 ：

- 使用 QnAInterface.vue 实现智能问答功能
- 采用类似ChatGPT的交互界面
- 支持消息历史记录、打字效果、加载状态指示
后端实现 ：

- 在 src/kb/qa.py 中实现问答逻辑
- 生成问题的embedding
- 在向量数据库中搜索相关文档片段
- 构建包含相关文档片段的提示词
- 调用语言模型生成回答
- 返回回答和参考来源
### 3.4 文档管理
前端实现 ：

- 使用 DocumentList.vue 实现文档管理功能
- 显示已上传的文档列表
- 支持删除文档操作
后端实现 ：

- 在 backend/main.py 中实现文档管理API
- 提供文档列表查询和删除功能
- 同步更新向量数据库中的相关数据
## 4. 技术实现细节
### 4.1 前端技术实现
Vue 3 Composition API ：

- 使用 setup 语法糖编写组件逻辑
- 使用 ref 和 computed 管理响应式状态
- 使用 onMounted 等生命周期钩子处理副作用
组件设计 ：

- 采用模块化组件设计，每个功能对应一个独立组件
- 使用Props和Events实现组件间通信
- 使用Vue Router实现页面导航（预留扩展）
样式设计 ：

- 使用CSS3实现现代化的UI设计
- 采用响应式设计，适配不同屏幕尺寸
- 使用CSS变量和动画提升用户体验
### 4.2 后端技术实现
FastAPI框架 ：

- 使用FastAPI实现RESTful API
- 自动生成API文档（/docs）
- 支持数据验证和类型提示
知识库管理 ：

- 使用ChromaDB作为向量数据库
- 实现文档分块策略，优化检索效果
- 支持增量构建，提高构建效率
embedding技术 ：

- 本地embedding：使用Sentence-Transformers库
- API embedding：支持OpenAI等第三方API
- 可配置的embedding模型选择
问答系统 ：

- 基于相似度搜索的文档检索
- 上下文感知的提示词构建
- 支持多种语言模型的集成
### 4.3 数据库设计
向量数据库 ：

- 使用ChromaDB存储文档向量和文本
- 自动管理向量索引，优化检索性能
- 支持增量更新和删除操作
文件存储 ：

- 使用本地文件系统存储上传的文档
- 存储路径： backend/uploads
- 支持PDF和Markdown格式文件
### 4.4 配置管理
环境变量 ：

- 使用 .env 文件管理配置项
- 支持不同环境的配置切换
- 包含API密钥、模型配置等敏感信息
配置项 ：

配置项 说明 默认值 DEEPSEEK_API_KEY DeepSeek API密钥 - DASHSCOPE_API_KEY DashScope API密钥 - EMBEDDING_MODEL Embedding模型选择 text-embedding-3-small LOCAL_EMBEDDING 是否使用本地embedding false LLM_MODEL 语言模型选择 deepseek-chat

## 5. 部署与运行
### 5.1 环境要求
前端 ：

- Node.js 16.0+
- npm 7.0+
后端 ：

- Python 3.10+
- 虚拟环境（推荐）
### 5.2 安装与部署
步骤1：克隆项目

```
git clone https://github.com/jimfrc/knowledgedb-rag.git
cd knowledgedb-rag
```
步骤2：配置环境变量

```
cp .env.example .env
# 编辑 .env 文件，填入相关API密钥
```
步骤3：安装后端依赖

```
python -m venv .venv
.venv\Scripts\activate  # Windows
# 或 source .venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
```
步骤4：安装前端依赖

```
cd frontend
npm install
cd ..
```
步骤5：启动服务

方法1：使用启动脚本

```
# Windows PowerShell
.\start_services.ps1
# 或 Windows CMD
.\start_services.bat
```
方法2：手动启动

```
# 启动后端服务
cd backend
..\.venv\Scripts\activate
python main.py

# 启动前端服务（新终端）
cd frontend
npm run dev
```
### 5.3 访问系统
- 前端服务： http://localhost:5174
- 后端API： http://localhost:8000
- API文档： http://localhost:8000/docs
## 6. API接口文档
### 6.1 文档相关接口
接口 方法 路径 功能 请求体 响应 上传文档 POST /api/documents/upload 上传PDF或Markdown文档 multipart/form-data {"filename": "文件名", "message": "上传成功"} 获取文档列表 GET /api/documents/list 获取已上传的文档列表 N/A [{"id": "文档ID", "filename": "文件名", "size": "文件大小", "upload_time": "上传时间"}] 删除文档 DELETE /api/documents/delete/{filename} 删除指定文档 N/A {"message": "删除成功"}

### 6.2 知识库相关接口
接口 方法 路径 功能 请求体 响应 构建知识库 POST /api/knowledgebase/build 构建知识库 {"incremental": true} {"message": "知识库构建成功", "document_count": 10} 向知识库提问 POST /api/knowledgebase/ask 基于知识库回答问题 {"question": "问题内容", "answer_only": false} {"answer": "回答内容", "sources": ["参考来源1", "参考来源2"]}

### 6.3 系统相关接口
接口 方法 路径 功能 请求体 响应 健康检查 GET /api/health 检查系统健康状态 N/A {"status": "healthy", "timestamp": "当前时间"} 获取系统信息 GET /api/system/info 获取系统信息 N/A {"version": "1.0.0", "models": ["模型1", "模型2"]}

## 7. 技术亮点与创新
### 7.1 技术亮点
1. 前后端分离架构 ：采用Vue 3 + FastAPI的现代化技术栈，提供良好的开发体验和用户体验
2. 类似ChatGPT的交互界面 ：智能问答模块采用类似ChatGPT的交互方式，支持消息历史、打字效果等功能
3. 本地/API双模式embedding ：支持使用本地模型或API进行embedding，提供更大的灵活性
4. 增量构建功能 ：支持知识库的增量构建，提高构建效率
5. 现代化UI设计 ：采用响应式设计，提供直观、美观的用户界面
6. 模块化设计 ：系统采用模块化设计，易于扩展和维护
7. 智能文档处理 ：支持PDF和Markdown文档的智能解析和处理
### 7.2 创新点
1. 本地embedding选项 ：提供本地embedding模型选项，减少对API的依赖，保护数据隐私
2. 高效的文档分块策略 ：采用智能文档分块算法，优化检索效果
3. 上下文感知的问答系统 ：基于检索到的相关文档片段生成回答，提高回答的准确性和相关性
4. 一键启动脚本 ：提供Windows和PowerShell两种启动脚本，简化部署和运行流程
5. 多模态文档支持 ：同时支持PDF和Markdown格式文档，满足不同场景的需求
## 8. 未来发展方向
### 8.1 功能扩展
1. 用户认证与授权 ：添加用户注册、登录功能，支持多用户协作
2. 文档版本管理 ：支持文档的版本控制，跟踪文档的修改历史
3. 高级搜索功能 ：添加高级搜索选项，支持按文档类型、日期等筛选
4. 多语言支持 ：支持多语言文档的处理和问答
5. 可视化分析 ：添加知识库分析和可视化功能，展示知识库的结构和内容分布
### 8.2 技术优化
1. 性能优化 ：优化向量数据库的检索性能，提高问答速度
2. 模型优化 ：集成更多先进的embedding和语言模型，提高问答质量
3. 存储优化 ：支持云存储和分布式存储，提高系统的可扩展性
4. 部署优化 ：提供容器化部署方案，支持Kubernetes集群部署
5. 监控与日志 ：添加系统监控和日志分析功能，提高系统的可维护性
### 8.3 应用场景扩展
1. 企业级知识库 ：针对企业内部知识管理需求，提供更全面的解决方案
2. 教育领域应用 ：支持教育资源的管理和智能问答，辅助教学
3. 医疗知识管理 ：针对医疗领域的知识管理需求，提供专业的解决方案
4. 法律知识管理 ：针对法律领域的知识管理需求，提供专业的解决方案
5. 个人知识管理 ：针对个人用户的知识管理需求，提供简洁、高效的解决方案
## 9. 总结与展望
本项目是一个基于RAG技术的知识管理系统，通过整合现代Web技术和AI技术，提供了一个直观、高效的知识管理解决方案。系统具有以下特点：

1. 功能完整 ：涵盖了文档上传、管理、知识库构建、智能问答等核心功能
2. 技术先进 ：采用Vue 3、FastAPI、ChromaDB等现代化技术栈
3. 用户友好 ：提供类似ChatGPT的交互界面，提升用户体验
4. 灵活可扩展 ：支持本地/API双模式embedding，模块化设计便于扩展
5. 易于部署 ：提供一键启动脚本，简化部署和运行流程
