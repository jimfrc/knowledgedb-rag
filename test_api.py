import requests
import os

def test_api():
    """测试文档上传和列表API"""
    # 创建测试文件
    test_file = "test_upload.md"
    with open(test_file, "w", encoding="utf-8") as f:
        f.write("# Test Document\nContent of test document")
    
    try:
        print("=== 测试文档上传API ===")
        url = "http://localhost:8000/api/documents/upload"
        files = {"file": open(test_file, "rb")}
        response = requests.post(url, files=files)
        print(f"上传状态码: {response.status_code}")
        print(f"上传响应: {response.json()}")
        
        print("\n=== 测试文档列表API ===")
        url = "http://localhost:8000/api/documents/list"
        response = requests.get(url)
        print(f"列表状态码: {response.status_code}")
        print(f"列表响应: {response.json()}")
        
    finally:
        # 清理测试文件
        if os.path.exists(test_file):
            os.remove(test_file)

if __name__ == "__main__":
    test_api()
