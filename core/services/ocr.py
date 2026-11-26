import pdfplumber

from ..utils import clean_text, split_words

SAMPLE_TEXT = """How Plants Make Food
Plants make their own food.
They use sunlight, water and air.
This process is called photosynthesis. The green colour in leaves is chlorophyll.
Leaves take in air through tiny pores called stomata.
The leaf makes sugar, which is the plant's food.
Key: photosynthesis, chlorophyll, stomata, sunlight"""


class _BaseOcrService:
    def extract(self, upload, filename=""):
        raise NotImplementedError


class StubOcrService(_BaseOcrService):
    name = "stub"

    def extract(self, upload, filename=""):
        text = ""
        name = (filename or getattr(upload, "name", "") or "").lower()
        content_type = (getattr(upload, "content_type", "") or "").lower()
        if name.endswith(".pdf") or content_type == "application/pdf":
            try:
                if hasattr(upload, "seek"):
                    upload.seek(0)
                with pdfplumber.open(upload) as pdf:
                    text = "\n".join((page.extract_text() or "") for page in pdf.pages)
            except Exception:
                text = ""
        if not clean_text(text):
            text = SAMPLE_TEXT
        text = clean_text(text)
        lines = [line.strip() for line in text.split("\n") if line.strip()]
        heading = next((line for line in lines if len(line) < 80), "Untitled chapter")
        paragraphs = [line for line in lines if line != heading and not line.lower().startswith("key")]
        key_terms = []
        for token in split_words(text):
            token_lower = token.lower()
            if token_lower in {
                "photosynthesis",
                "chlorophyll",
                "stomata",
                "sunlight",
                "sugar",
                "leaves",
            } and token_lower not in key_terms:
                key_terms.append(token_lower)
        return {
            "text": text,
            "structure": {
                "headings": [heading],
                "paragraphs": paragraphs,
                "key_terms": key_terms,
                "diagram_captions": [],
            },
            "word_count": len(split_words(text)),
        }


class RealOcrService(_BaseOcrService):
    name = "real"

    def extract(self, upload, filename=""):
        raise NotImplementedError("Configure a multimodal OCR provider and implement RealOcrService.extract")
