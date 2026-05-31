import re
import docx
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

def extract_text_from_docx(file_stream) -> str:
    """Đọc toàn bộ văn bản từ một stream file docx."""
    doc = docx.Document(file_stream)
    full_text = []
    for para in doc.paragraphs:
        full_text.append(para.text)
    return '\n'.join(full_text)

def create_docx_from_markdown(md_text: str, output_path: str):
    """
    Tạo file docx từ văn bản markdown (chỉ hỗ trợ #, ##, ### và in đậm **).
    Lưu ý: MVP parser.
    """
    doc = docx.Document()
    
    lines = md_text.split('\n')
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Parse headings
        if line.startswith('# '):
            p = doc.add_heading(level=1)
            _add_formatted_text(p, line[2:].strip())
        elif line.startswith('## '):
            p = doc.add_heading(level=2)
            _add_formatted_text(p, line[3:].strip())
        elif line.startswith('### '):
            p = doc.add_heading(level=3)
            _add_formatted_text(p, line[4:].strip())
        elif line.startswith('#### '):
            p = doc.add_heading(level=4)
            _add_formatted_text(p, line[5:].strip())
        elif line.startswith('- ') or line.startswith('* '):
            p = doc.add_paragraph(style='List Bullet')
            _add_formatted_text(p, line[2:].strip())
        else:
            p = doc.add_paragraph()
            # Xóa các định dạng như `1. ` nếu đó là markdown list cơ bản (tuỳ chọn)
            _add_formatted_text(p, line)
            
    doc.save(output_path)

def _add_formatted_text(paragraph, text: str):
    """
    Hàm nội bộ để thêm text vào paragraph, hỗ trợ in đậm (bold) bằng **text**.
    """
    # Regex tìm các đoạn in đậm **text**
    parts = re.split(r'(\*\*.*?\*\*)', text)
    for part in parts:
        if part.startswith('**') and part.endswith('**'):
            # In đậm
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        else:
            # Chữ thường
            paragraph.add_run(part)
