import sys
import os

# 将项目根目录添加到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, UploadFile, File, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import shutil
import tempfile
from dotenv import load_dotenv

# 导入现有的知识库功能
from src.kb.loader import KnowledgeBaseLoader
from src.kb.qa import KnowledgeBaseQA

# 加载环境变量
# 明确指定.env文件路径
dotenv_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env')
load_dotenv(dotenv_path=dotenv_path)

# 打印调试信息
print(f"[DEBUG] Backend loading .env from: {dotenv_path}")
print(f"[DEBUG] Backend DEEPSEEK_API_KEY loaded: {os.getenv('DEEPSEEK_API_KEY') is not None}")
print(f"[DEBUG] Backend DASHSCOPE_API_KEY loaded: {os.getenv('DASHSCOPE_API_KEY') is not None}")

# 创建FastAPI应用
app = FastAPI(title="Knowledge Base API", version="1.0.0")

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vue开发服务器地址
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 上传目录
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# 请求模型
class QuestionRequest(BaseModel):
    question: str
    answer_only: bool = False

class BuildKnowledgeBaseRequest(BaseModel):
    incremental: bool = False
    embedding_option: str = "api"  # "api" or "local"

# 文档上传API
@app.post("/api/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    """上传文档（PDF或Markdown）"""
    # 检查文件类型
    if not (file.filename.endswith(".pdf") or file.filename.endswith(".md")):
        raise HTTPException(status_code=400, detail="Only PDF and Markdown files are supported")
    
    # 保存文件
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    return {"message": "File uploaded successfully", "filename": file.filename, "path": file_path}

# 获取已上传文档列表API
@app.get("/api/documents/list")
def list_documents():
    """获取已上传的文档列表（包括子目录）"""
    documents = []
    for root, dirs, files in os.walk(UPLOAD_DIR):
        for filename in files:
            if filename.endswith(".pdf") or filename.endswith(".md"):
                file_path = os.path.join(root, filename)
                # 获取相对路径作为展示路径
                rel_path = os.path.relpath(file_path, UPLOAD_DIR)
                file_size = os.path.getsize(file_path)
                documents.append({
                    "filename": filename,
                    "rel_path": rel_path,
                    "size": file_size,
                    "path": file_path
                })
    return {"documents": documents}

# 删除文档API
@app.delete("/api/documents/delete/{filename:path}")
def delete_document(filename: str):
    """删除指定文档（支持子目录）"""
    file_path = os.path.join(UPLOAD_DIR, filename)
    if os.path.exists(file_path):
        os.remove(file_path)
        return {"message": "File deleted successfully"}
    else:
        raise HTTPException(status_code=404, detail="File not found")

# 构建知识库API
@app.post("/api/knowledgebase/build")
def build_knowledge_base(request: BuildKnowledgeBaseRequest = Body(default_factory=BuildKnowledgeBaseRequest)):
    """构建知识库"""
    try:
        # 检查上传目录是否有文档（包括子目录）
        documents = []
        for root, dirs, files in os.walk(UPLOAD_DIR):
            for f in files:
                if f.endswith(".pdf") or f.endswith(".md"):
                    documents.append(os.path.join(root, f))
        if not documents:
            raise HTTPException(status_code=400, detail="No documents found in upload directory or its subdirectories")
        
        # 构建知识库
        loader = KnowledgeBaseLoader(UPLOAD_DIR, "./chroma_db")
        loader.build_knowledge_base(incremental=request.incremental, embedding_option=request.embedding_option)
        
        return {"message": "Knowledge base built successfully", "documents_count": len(documents), "incremental": request.incremental}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 提问API
@app.post("/api/knowledgebase/ask")
def ask_question(request: QuestionRequest):
    """向知识库提问"""
    try:
        # 加载向量存储
        loader = KnowledgeBaseLoader(UPLOAD_DIR, "./chroma_db")
        vector_store = loader.load_vector_store()
        
        # 初始化QA系统
        qa = KnowledgeBaseQA(vector_store)
        
        # 获取答案
        result = qa.ask_question(request.question, answer_only=request.answer_only)
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
