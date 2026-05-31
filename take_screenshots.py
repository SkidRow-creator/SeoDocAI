from playwright.sync_api import sync_playwright
import time
import os
import docx

def create_dummy_docx(filename: str):
    doc = docx.Document()
    doc.add_paragraph("This is a dummy test for taking a screenshot.")
    doc.save(filename)

def take_screenshot():
    dummy_file = "dummy_screenshot.docx"
    create_dummy_docx(dummy_file)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto('http://localhost:8000')
        page.wait_for_load_state("networkidle")
        
        # Take a screenshot of the initial page
        page.screenshot(path=r'C:\Users\Admin\.gemini\antigravity-ide\brain\cce1be71-0b2a-48cb-bb8b-9ace920d0b04\screenshot_initial.png')
        
        # Fill form and submit to take screenshot of error/success
        page.fill("#keyword", "Kiểm thử tự động UI")
        page.set_input_files("#fileInput", dummy_file)
        page.click("#submitBtn")
        
        # Wait a bit for the loading state to show up
        time.sleep(1)
        page.screenshot(path=r'C:\Users\Admin\.gemini\antigravity-ide\brain\cce1be71-0b2a-48cb-bb8b-9ace920d0b04\screenshot_loading.png')
        
        # Wait for either success or error
        page.wait_for_function(
            "document.querySelector('#successState:not(.hidden)') || document.querySelector('#errorState:not(.hidden)')", 
            timeout=60000
        )
        
        # Take final screenshot
        page.screenshot(path=r'C:\Users\Admin\.gemini\antigravity-ide\brain\cce1be71-0b2a-48cb-bb8b-9ace920d0b04\screenshot_result.png')
        
        browser.close()
    
    os.remove(dummy_file)

if __name__ == "__main__":
    take_screenshot()
