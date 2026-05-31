import os
import tempfile
import uuid
from fastapi import FastAPI, Request, File, Form, UploadFile, HTTPException, BackgroundTasks
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
import logging

from core.doc_handler import extract_text_from_docx, create_docx_from_markdown
from core.seo_processor import process_seo_content

app = FastAPI(title="SeoDocAI", description="Công cụ AI tối ưu SEO cho văn bản DOCX")

# Hỗ trợ CORS nếu cần
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Cấu hình thư mục tĩnh và templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")

@app.post("/api/optimize")
async def optimize_doc(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    keyword: str = Form(...)
):
    if not file.filename.endswith(('.docx', '.doc')):
        raise HTTPException(status_code=400, detail="Chỉ hỗ trợ định dạng file .docx hoặc .doc")

    if not keyword or not keyword.strip():
        raise HTTPException(status_code=400, detail="Vui lòng cung cấp từ khóa chính (focus keyword)")

    logger.info(f"Bắt đầu xử lý file: {file.filename} với từ khoá: {keyword}")

    try:
        # Bước 1: Đọc text từ file upload
        input_text = extract_text_from_docx(file.file)
        if not input_text.strip():
            raise HTTPException(status_code=400, detail="Không tìm thấy văn bản trong file.")
            
        logger.info(f"Đã trích xuất {len(input_text)} ký tự từ file.")

        # Bước 2: Gọi AI để tối ưu hóa SEO
        optimized_md = process_seo_content(text=input_text, focus_keyword=keyword)
        logger.info("Đã nhận được phản hồi từ Gemini.")

        # Bước 3: Ghi ra file docx mới tạm thời
        output_filename = f"optimized_{uuid.uuid4().hex[:8]}.docx"
        temp_dir = tempfile.gettempdir()
        output_filepath = os.path.join(temp_dir, output_filename)
        
        create_docx_from_markdown(optimized_md, output_filepath)
        
        # Bước 4: Trả file về cho client
        # Sử dụng background_tasks để xóa file sau khi trả về
        def cleanup_file(path: str):
            try:
                os.remove(path)
                logger.info(f"Đã dọn dẹp file tạm: {path}")
            except Exception as e:
                logger.error(f"Không thể dọn dẹp file tạm {path}: {e}")

        background_tasks.add_task(cleanup_file, output_filepath)

        return FileResponse(
            path=output_filepath, 
            filename=f"SEO_{file.filename}", 
            media_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        )

    except HTTPException:
        # Re-raise HTTPException để giữ nguyên status code
        raise
    except Exception as e:
        logger.error(f"Lỗi khi xử lý: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
