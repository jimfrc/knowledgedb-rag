from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain.embeddings.base import Embeddings
from langchain_community.embeddings import HuggingFaceEmbeddings
from dotenv import load_dotenv
import os
import shutil
import requests
import json
import PyPDF2
from pdf2image import convert_from_path
import pytesseract
from PIL import Image
import tempfile
from langchain_community.document_loaders.base import BaseLoader
from langchain_community.docstore.document import Document


class PDFLoader(BaseLoader):
    """自定义PDF加载器，支持OCR功能"""
    def __init__(self, file_path, ocr_language='chi_sim+eng'):
        self.file_path = file_path
        self.ocr_language = ocr_language
    
    def load(self):
        """加载PDF文件，支持OCR"""
        texts = self._extract_text_from_pdf()
        return [Document(page_content=texts, metadata={"source": self.file_path})]
    
    def _extract_text_from_pdf(self):
        """从PDF中提取文本，如需要则使用OCR"""
        # 尝试直接提取文本
        text = self._direct_text_extraction()
        
        # 如果直接提取的文本太少（可能是扫描版PDF），使用OCR
        if not text or len(text.strip()) < 100:
            print(f"[INFO] PDF {os.path.basename(self.file_path)} seems to be scanned, using OCR...")
            text = self._ocr_text_extraction()
        
        return text
    
    def _direct_text_extraction(self):
        """直接从PDF中提取文本"""
        text = ""
        try:
            with open(self.file_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                for page_num in range(len(reader.pages)):
                    page = reader.pages[page_num]
                    page_text = page.extract_text()
                    if page_text:
                        text += f"\n\n--- Page {page_num + 1} ---\n\n"
                        text += page_text
        except Exception as e:
            print(f"[WARNING] Direct text extraction failed: {str(e)}")
        
        return text
    
    def _ocr_text_extraction(self):
        """使用OCR从PDF中提取文本"""
        text = ""
        try:
            # 将PDF转换为图像
            images = convert_from_path(self.file_path)
            
            for i, image in enumerate(images):
                # 使用OCR提取文本
                page_text = pytesseract.image_to_string(image, lang=self.ocr_language)
                if page_text:
                    text += f"\n\n--- Page {i + 1} ---\n\n"
                    text += page_text
        except Exception as e:
            print(f"[WARNING] OCR extraction failed: {str(e)}")
            import traceback
            traceback.print_exc()
        
        return text


class AliyunEmbeddings(Embeddings):
    """自定义阿里云百炼Embeddings类"""
    def __init__(self, api_key, model="text-embedding-v4"):
        self.api_key = api_key
        self.model = model
        # 阿里云百炼API的兼容OpenAI格式的endpoint
        self.url = "https://dashscope.aliyuncs.com/compatible-mode/v1/embeddings"
    
    def embed_documents(self, texts):
        """获取多个文档的embedding"""
        # 确保texts是字符串列表
        if not isinstance(texts, list):
            texts = [texts]
        
        # 过滤空字符串
        texts = [text for text in texts if text and isinstance(text, str)]
        
        if not texts:
            return []
        
        # 阿里云百炼API配置
        api_key = self.api_key
        model = self.model
        url = self.url
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "Accept": "application/json"
        }
        
        # 确保输入文本数量不超过API限制（阿里云限制一次不超过10条）
        batch_size = 10
        all_embeddings = []
        
        for i in range(0, len(texts), batch_size):
            batch_texts = texts[i:i+batch_size]
            
            # 阿里云百炼API需要的请求格式
            data = {
                "model": model,
                "input": batch_texts
            }
            
            try:
                print(f"[DEBUG] Sending batch {i//batch_size + 1}/{(len(texts)-1)//batch_size + 1} to Aliyun API")
                print(f"[DEBUG] URL: {url}")
                print(f"[DEBUG] Request data size: {len(batch_texts)} texts")
                
                # 使用requests库发送请求，更简单可靠
                import requests
                
                response = requests.post(
                    url,
                    json=data,
                    headers=headers,
                    timeout=30
                )
                
                print(f"[DEBUG] Response status: {response.status_code}")
                print(f"[DEBUG] Response data: {response.text}")
                
                # 检查响应状态
                response.raise_for_status()  # 自动引发HTTP错误
                
                # 解析响应
                result = response.json()
                
                # 处理阿里云百炼API的响应格式
                if "output" in result and "embeddings" in result["output"]:
                    # 阿里云百炼API的正确响应格式
                    embeddings = result["output"]["embeddings"]
                elif "data" in result:
                    # 兼容OpenAI格式的响应
                    embeddings = [item["embedding"] for item in result["data"]]
                else:
                    raise Exception(f"Unexpected API response format: {result}")
                
                all_embeddings.extend(embeddings)
                
            except requests.exceptions.RequestException as e:
                print(f"[ERROR] Batch {i//batch_size + 1} failed: API request error: {str(e)}")
                import traceback
                traceback.print_exc()
                raise
            except json.JSONDecodeError as e:
                print(f"[ERROR] Batch {i//batch_size + 1} failed: JSON decode error: {str(e)}")
                import traceback
                traceback.print_exc()
                raise
            except Exception as e:
                print(f"[ERROR] Batch {i//batch_size + 1} failed: {type(e).__name__}: {str(e)}")
                import traceback
                traceback.print_exc()
                raise
        
        return all_embeddings
    
    def embed_query(self, text):
        """获取查询文本的embedding"""
        if not isinstance(text, str):
            text = str(text)
        
        # 确保文本不为空
        if not text.strip():
            # 返回一个默认的零向量作为备选
            return [0.0] * 1024  # 使用默认维度1024
        
        try:
            embeddings = self.embed_documents([text])
            if embeddings and len(embeddings) > 0:
                return embeddings[0]
            else:
                # 如果没有获取到有效嵌入，返回默认零向量
                print(f"[WARNING] Failed to get embedding for query: {text}")
                return [0.0] * 1024  # 使用默认维度1024
        except Exception as e:
            print(f"[ERROR] Error in embed_query: {type(e).__name__}: {str(e)}")
            import traceback
            traceback.print_exc()
            # 返回默认零向量作为备选
            return [0.0] * 1024  # 使用默认维度1024

class KnowledgeBaseLoader:
    def __init__(self, kb_dir, persist_dir="./chroma_db", api_key=None):
        # 明确指定.env文件路径
        dotenv_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), '.env')
        load_dotenv(dotenv_path=dotenv_path)
        
        # 打印调试信息
        print(f"[DEBUG] Loading .env from: {dotenv_path}")
        print(f"[DEBUG] DEEPSEEK_API_KEY loaded: {os.getenv('DEEPSEEK_API_KEY') is not None}")
        print(f"[DEBUG] DASHSCOPE_API_KEY loaded: {os.getenv('DASHSCOPE_API_KEY') is not None}")
        
        self.kb_dir = kb_dir
        self.persist_dir = persist_dir
        self.api_key = api_key or os.getenv("DEEPSEEK_API_KEY")
        
        # 检查阿里云API密钥
        self.dashscope_api_key = os.getenv("DASHSCOPE_API_KEY")
        
        # 初始化embeddings - 默认使用API
        self.embedding_option = "api"
        self.embeddings = self._get_embeddings("api")
        
        # Initialize text splitter
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", " ", "", "\r\n\r\n", "\r\n"]
        )
    
    def _get_embeddings(self, option):
        """根据选项获取embeddings
        
        Args:
            option: "api" 或 "local"
        """
        if option == "api":
            # 使用阿里云百炼API
            if not self.dashscope_api_key:
                raise ValueError("DASHSCOPE_API_KEY is required for API embedding. Please set it in .env file.")
            
            print("[INFO] Using Aliyun API for embeddings")
            return AliyunEmbeddings(
                api_key=self.dashscope_api_key,
                model="text-embedding-v4"
            )
        elif option == "local":
            # 使用本地sentence-transformers模型
            print("[INFO] Using local model for embeddings")
            return HuggingFaceEmbeddings(
                model_name="Qwen/Qwen3-Embedding-0.6B",  # 轻量级模型
                model_kwargs={"device": "cpu"},  # 使用CPU
                encode_kwargs={"normalize_embeddings": True}  # 归一化向量
            )
        else:
            raise ValueError(f"Invalid embedding option: {option}")
    
    def load_documents(self):
        """Load all markdown and PDF documents from the knowledge base directory and subdirectories"""
        documents = []
        
        # 加载markdown文件（递归加载子目录）
        try:
            md_loader = DirectoryLoader(
                self.kb_dir,
                glob="**/*.md",  # 使用**递归匹配所有子目录
                loader_cls=TextLoader,
                loader_kwargs={"encoding": "utf-8-sig"},  # 使用utf-8-sig处理带有BOM的UTF-8文件
                recursive=True  # 设置为True以递归加载子目录
            )
            md_docs = md_loader.load()
            documents.extend(md_docs)
            print(f"[INFO] Loaded {len(md_docs)} markdown files")
        except Exception as e:
            print(f"[ERROR] Failed to load markdown files: {str(e)}")
            import traceback
            traceback.print_exc()
        
        # 加载PDF文件（递归加载子目录）
        pdf_files = []
        for root, dirs, files in os.walk(self.kb_dir):
            for file in files:
                if file.lower().endswith('.pdf'):
                    pdf_files.append(os.path.join(root, file))
        
        for pdf_file_path in pdf_files:
            pdf_file = os.path.basename(pdf_file_path)
            pdf_loader = PDFLoader(pdf_file_path)
            try:
                pdf_docs = pdf_loader.load()
                documents.extend(pdf_docs)
                print(f"[INFO] Loaded PDF: {pdf_file_path}")
            except Exception as e:
                print(f"[WARNING] Failed to load PDF {pdf_file_path}: {str(e)}")
        
        return documents
    
    def process_documents(self, documents):
        """Split documents into chunks"""
        return self.text_splitter.split_documents(documents)
    
    def create_vector_store(self, documents, incremental=False):
        """Create vector store from processed documents
        
        Args:
            documents: 要添加的文档列表
            incremental: 是否增量添加到现有向量存储
        """
        if incremental and os.path.exists(self.persist_dir):
            # 增量添加：加载现有向量存储并添加新文档
            print(f"Loading existing vector store from {self.persist_dir}...")
            vector_store = Chroma(
                persist_directory=self.persist_dir,
                embedding_function=self.embeddings
            )
            
            print(f"Adding {len(documents)} new documents to existing vector store...")
            vector_store.add_documents(documents)
        else:
            # 非增量添加：删除现有向量存储并创建新的
            if os.path.exists(self.persist_dir):
                print(f"Clearing existing vector store at {self.persist_dir}...")
                shutil.rmtree(self.persist_dir)
            
            print(f"Creating new vector store with {len(documents)} documents...")
            vector_store = Chroma.from_documents(
                documents=documents,
                embedding=self.embeddings,
                persist_directory=self.persist_dir
            )
        
        return vector_store
    
    def load_vector_store(self):
        """Load existing vector store"""
        if not os.path.exists(self.persist_dir):
            raise ValueError(f"Vector store not found at {self.persist_dir}. Please build the knowledge base first.")
        
        return Chroma(
            persist_directory=self.persist_dir,
            embedding_function=self.embeddings
        )
    
    def build_knowledge_base(self, incremental=False, embedding_option="api"):
        """Complete pipeline to build knowledge base
        
        Args:
            incremental: 是否增量添加到现有知识库
            embedding_option: 使用的embedding选项，"api" 或 "local"
        """
        # 更新embedding选项
        if embedding_option != self.embedding_option:
            self.embedding_option = embedding_option
            self.embeddings = self._get_embeddings(embedding_option)
        
        print("Loading documents...")
        documents = self.load_documents()
        print(f"Loaded {len(documents)} documents")
        
        print("Processing documents...")
        chunks = self.process_documents(documents)
        print(f"Created {len(chunks)} document chunks")
        
        print("Creating vector store...")
        vector_store = self.create_vector_store(chunks, incremental=incremental)
        print(f"Knowledge base built successfully! Vector store persisted at {self.persist_dir}")
        
        return vector_store
