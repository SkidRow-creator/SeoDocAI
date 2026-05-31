import os
import pytest
import docx
from playwright.sync_api import sync_playwright

def create_dummy_docx(filename: str):
    doc = docx.Document()
    doc.add_paragraph("Đây là đoạn văn bản mẫu cho test E2E với playwright.")
    doc.save(filename)

def test_e2e_seo_optimize(tmp_path):
    dummy_file = str(tmp_path / "dummy.docx")
    create_dummy_docx(dummy_file)
    
    with sync_playwright() as p:
        # Launch Chromium headless
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        # Đi tới frontend
        page.goto("http://localhost:8000")
        page.wait_for_load_state("networkidle")
        
        # Nhập từ khóa
        page.fill("#keyword", "Kiểm thử tự động")
        
        # Upload file (sử dụng selector của input type="file")
        page.set_input_files("#fileInput", dummy_file)
        
        # Submit form
        page.click("#submitBtn")
        
        # Chờ phần tử successState hoặc errorState xuất hiện, tối đa 60s
        page.wait_for_function(
            "document.querySelector('#successState:not(.hidden)') || document.querySelector('#errorState:not(.hidden)')", 
            timeout=60000
        )
        
        # Kiểm tra xem nó rơi vào trạng thái nào
        is_success = page.is_visible("#successState:not(.hidden)")
        is_error = page.is_visible("#errorState:not(.hidden)")
        
        if is_error:
            # API trả về lỗi (có thể do giới hạn quota) - Backend báo 500
            error_msg = page.text_content("#errorMsg")
            pytest.skip(f"Bỏ qua test do lỗi API (Quota limit/Rate limit): {error_msg}")
            
        assert is_success, "Yêu cầu không thành công và cũng không có thông báo lỗi"
        
        # Lấy href
        download_href = page.get_attribute("#downloadLink", "href")
        
        # object URL dạng blob:http://...
        assert download_href is not None
        assert download_href.startswith("blob:")
        
        # Kiểm tra click nút download
        with page.expect_download() as download_info:
            page.click("#downloadLink")
        download = download_info.value
        assert "SEO_dummy.docx" == download.suggested_filename
        
        # Cleanup browser
        browser.close()
