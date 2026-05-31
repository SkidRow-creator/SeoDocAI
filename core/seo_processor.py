import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

# Cấu hình API Key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY and GEMINI_API_KEY != "YOUR_API_KEY_HERE":
    genai.configure(api_key=GEMINI_API_KEY)

# Sử dụng model gemini-3.1-pro-preview
MODEL_NAME = 'gemini-3.1-pro-preview'
FALLBACK_MODEL_NAME = 'gemini-3.5-flash'


def process_seo_content(text: str, focus_keyword: str) -> str:
    """
    Nhận văn bản đầu vào và từ khóa chính, trả về văn bản đã được tối ưu hóa SEO.
    Cấu trúc trả về là Markdown, với các heading (#, ##, ###) rõ ràng.
    """
    if not GEMINI_API_KEY or GEMINI_API_KEY == "YOUR_API_KEY_HERE":
        raise ValueError("Chưa cấu hình GEMINI_API_KEY trong file .env")

    # Cấu hình model với max_output_tokens tối đa (8192) để đảm bảo không bị ngắt quãng với bài dài
    generation_config = {
        "temperature": 0.7,
        "top_p": 0.95,
        "top_k": 40,
        "max_output_tokens": 8192,
    }

    model = genai.GenerativeModel(
        model_name=MODEL_NAME,
        generation_config=generation_config,
    )

    prompt = f"""Bạn là một chuyên gia SEO hàng đầu của Google. Nhiệm vụ của bạn là tối ưu hóa văn bản đầu vào để đạt điểm SEO cao nhất với từ khóa chính (focus keyword) được cung cấp.

TỪ KHÓA CHÍNH: "{focus_keyword}"

YÊU CẦU:
1. Phân tích nội dung văn bản đầu vào.
2. Viết thêm và mở rộng nội dung để đảm bảo tính bao quát, chuyên sâu về chủ đề.
3. Tổ chức lại bài viết với cấu trúc Heading chuẩn SEO (H1 cho tiêu đề bài viết, H2 cho các ý chính, H3 cho ý phụ). Sử dụng định dạng Markdown (# cho H1, ## cho H2, ### cho H3). H1 chỉ được xuất hiện 1 lần ở đầu bài.
4. Tối ưu hóa từ khóa: Chèn từ khóa chính và các từ khóa phụ (LSI keywords) một cách tự nhiên vào bài viết (tiêu đề, heading, đoạn mở đầu, kết luận và rải rác trong bài). Tránh nhồi nhét từ khóa (keyword stuffing). Mật độ từ khóa nên ở mức 1-2%.
5. Cải thiện ngữ pháp, tính logic và độ trôi chảy của câu văn.
6. Đầu ra CHỈ BAO GỒM nội dung bài viết đã tối ưu dưới dạng Markdown. KHÔNG CẦN giải thích hay bình luận thêm về những gì bạn đã làm.

VĂN BẢN ĐẦU VÀO:
{text}
"""
    
    # Đối với bài viết cực kỳ dài, có thể cần chunking. Ở đây với gemini-1.5-pro có context window rất lớn
    # nên việc đưa toàn bộ text vào 1 prompt (nếu file < vài trăm trang) là hoàn toàn khả thi.
    try:
        model = genai.GenerativeModel(MODEL_NAME, generation_config=generation_config)
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        # Import exception tại đây để bắt lỗi API (tránh import lỗi nếu thư viện thay đổi)
        try:
            from google.api_core.exceptions import ResourceExhausted
            if isinstance(e, ResourceExhausted):
                import logging
                logging.warning(f"[{MODEL_NAME}] Quota/Rate Limit exceeded. Switching to fallback model: {FALLBACK_MODEL_NAME}")
                fallback_model = genai.GenerativeModel(FALLBACK_MODEL_NAME, generation_config=generation_config)
                response = fallback_model.generate_content(prompt)
                return response.text
        except ImportError:
            pass
        
        # Ném lại lỗi nếu không phải do ResourceExhausted hoặc fallback cũng thất bại
        raise e
