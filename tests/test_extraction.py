
from app.services.extraction_service import extract_text


def test_txt_extraction():

    text = extract_text("tests/sample.txt")

    assert "Palm Mind" in text
