import os
import io
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
from main import app

client = TestClient(app)

def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]

@patch('main.process_seo_content')
def test_optimize_endpoint_success(mock_process, sample_docx_path):
    # Arrange
    mock_process.return_value = "Mocked SEO content"
    
    with open(sample_docx_path, "rb") as f:
        file_content = f.read()

    # Act
    response = client.post(
        "/api/optimize",
        data={"keyword": "test keyword"},
        files={"file": ("test.docx", file_content, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
    )

    # Assert
    assert response.status_code == 200
    assert response.headers["content-disposition"].startswith("attachment")
    assert "SEO_test.docx" in response.headers["content-disposition"]
    assert response.headers["content-type"] == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    
    mock_process.assert_called_once()
    
@patch('main.process_seo_content')
def test_optimize_endpoint_api_error(mock_process, sample_docx_path):
    # Arrange
    mock_process.side_effect = Exception("API Quota Error")
    
    with open(sample_docx_path, "rb") as f:
        file_content = f.read()

    # Act
    response = client.post(
        "/api/optimize",
        data={"keyword": "test keyword"},
        files={"file": ("test.docx", file_content, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
    )

    # Assert
    assert response.status_code == 500
    assert "API Quota Error" in response.json()["detail"]
