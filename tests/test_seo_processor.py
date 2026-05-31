import pytest
from unittest.mock import patch, MagicMock
from core.seo_processor import process_seo_content

@patch('core.seo_processor.genai.GenerativeModel')
def test_process_seo_content_success(mock_model_class):
    # Arrange
    mock_model_instance = MagicMock()
    mock_response = MagicMock()
    mock_response.text = "# Tối ưu SEO\nNội dung đã tối ưu."
    mock_model_instance.generate_content.return_value = mock_response
    mock_model_class.return_value = mock_model_instance
    
    # Act
    # Đặt GEMINI_API_KEY environment variable để bypass việc check key nếu cần
    # Hoặc test đã mock genai thì ta cần đảm bảo logic check key không throw error
    with patch('core.seo_processor.GEMINI_API_KEY', 'fake_key'):
        result = process_seo_content("Test content", "keyword")
    
    # Assert
    assert result == "# Tối ưu SEO\nNội dung đã tối ưu."
    mock_model_instance.generate_content.assert_called_once()
    args, kwargs = mock_model_instance.generate_content.call_args
    assert "keyword" in args[0]
    assert "Test content" in args[0]

@patch('core.seo_processor.genai.GenerativeModel')
def test_process_seo_content_no_api_key(mock_model_class):
    # Act & Assert
    with patch('core.seo_processor.GEMINI_API_KEY', ''):
        with pytest.raises(ValueError, match="Chưa cấu hình GEMINI_API_KEY"):
            process_seo_content("Test content", "keyword")

@patch('core.seo_processor.genai.GenerativeModel')
def test_process_seo_content_safety_block(mock_model_class):
    # Arrange
    mock_model_instance = MagicMock()
    mock_response = MagicMock()
    # Giả lập property text ném Exception khi bị block
    type(mock_response).text = property(lambda self: self._raise_error())
    mock_response.prompt_feedback = "Blocked due to safety"
    
    def _raise_error():
        raise Exception("Cannot access text")
    
    mock_response._raise_error = _raise_error
    mock_model_instance.generate_content.return_value = mock_response
    mock_model_class.return_value = mock_model_instance
    
    # Act & Assert
    with patch('core.seo_processor.GEMINI_API_KEY', 'fake_key'):
        with pytest.raises(ValueError, match="Lỗi phản hồi từ Gemini"):
            process_seo_content("Unsafe content", "keyword")

@patch('core.seo_processor.genai.GenerativeModel')
def test_process_seo_content_api_error(mock_model_class):
    # Arrange
    mock_model_instance = MagicMock()
    mock_model_instance.generate_content.side_effect = Exception("API timeout")
    mock_model_class.return_value = mock_model_instance
    
    # Act & Assert
    with patch('core.seo_processor.GEMINI_API_KEY', 'fake_key'):
        with pytest.raises(Exception, match="API timeout"):
            process_seo_content("Content", "keyword")
