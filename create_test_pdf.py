import os
import sys

# 创建测试目录
os.makedirs('test_pdf', exist_ok=True)

# 创建简单的PDF文件（使用PyPDF2）
from PyPDF2 import PdfWriter, PdfReader
from PyPDF2.generic import (NameObject, TextStringObject, ArrayObject, NumberObject, DictionaryObject)

# 创建一个新的PDF文件
writer = PdfWriter()
page = writer.add_blank_page(width=595.276, height=841.89)  # A4尺寸

# 添加文本内容（PyPDF2不直接支持文本绘制，需要使用更复杂的方法
# 这里我们只创建一个空PDF，然后可以手动添加内容进行测试

# 保存PDF文件
with open('test_pdf/test.pdf', 'wb') as f:
    writer.write(f)

print("测试PDF目录和文件已创建")
print("请手动向test_pdf/test.pdf添加一些内容，然后运行测试命令")
