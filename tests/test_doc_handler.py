import os
import pytest
import docx
from io import BytesIO
from core.doc_handler import extract_text_from_docx, create_docx_from_markdown

def test_extract_text_from_valid_docx():
    # Arrange
    doc = docx.Document()
    doc.add_paragraph("Hello World!")
    doc.add_paragraph("This is a test.")
    file_stream = BytesIO()
    doc.save(file_stream)
    file_stream.seek(0)
    
    # Act
    text = extract_text_from_docx(file_stream)
    
    # Assert
    assert "Hello World!" in text
    assert "This is a test." in text

def test_extract_text_from_empty_docx():
    # Arrange
    doc = docx.Document()
    file_stream = BytesIO()
    doc.save(file_stream)
    file_stream.seek(0)
    
    # Act
    text = extract_text_from_docx(file_stream)
    
    # Assert
    assert text.strip() == ""

def test_extract_text_from_invalid_file():
    # Arrange
    invalid_stream = BytesIO(b"This is not a docx file format")
    invalid_stream.seek(0)
    
    # Act & Assert
    with pytest.raises(Exception):
        extract_text_from_docx(invalid_stream)

def test_create_docx_from_markdown_basic(tmp_path):
    # Arrange
    md_text = "# Header 1\n## Header 2\n### Header 3\n#### Header 4\n- List item 1\n* List item 2\nNormal paragraph with **bold** text."
    output_path = tmp_path / "test_output.docx"
    
    # Act
    create_docx_from_markdown(md_text, str(output_path))
    
    # Assert
    assert os.path.exists(output_path)
    # Read back to verify
    doc = docx.Document(str(output_path))
    paras = [p.text for p in doc.paragraphs]
    assert "Header 1" in paras
    assert "Header 2" in paras
    assert "Header 3" in paras
    assert "Header 4" in paras
    assert "List item 1" in paras
    assert "List item 2" in paras
    assert "Normal paragraph with bold text." in paras
    # Check bold formatting
    bold_found = False
    for p in doc.paragraphs:
        if "Normal paragraph" in p.text:
            for run in p.runs:
                if run.bold and "bold" in run.text:
                    bold_found = True
    assert bold_found

def test_create_docx_from_markdown_complex(tmp_path):
    # Arrange
    # complex markdown that might break a naive parser
    md_text = """
    # Introduction
    
    This is a paragraph.
    
    > This is a blockquote
    
    ```python
    def test():
        pass
    ```
    
    | Table | Header |
    | --- | --- |
    | Cell | Cell |
    """
    output_path = tmp_path / "test_complex.docx"
    
    # Act - shouldn't crash
    create_docx_from_markdown(md_text, str(output_path))
    
    # Assert
    assert os.path.exists(output_path)
    doc = docx.Document(str(output_path))
    text = "\n".join([p.text for p in doc.paragraphs])
    assert "Introduction" in text
    assert "This is a paragraph." in text
