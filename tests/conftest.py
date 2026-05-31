import os
import sys
import pytest

# Add the project root to the python path so that we can import from core and main
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import docx

@pytest.fixture
def sample_docx_path(tmp_path):
    """Fixture to create a temporary dummy docx file path."""
    file_path = str(tmp_path / "test.docx")
    doc = docx.Document()
    doc.add_paragraph("This is a dummy test for e2e.")
    doc.save(file_path)
    return file_path
