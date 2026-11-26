from django.conf import settings

from core.services import get_service
from core.utils import clean_text, estimate_study_minutes, split_words, syllabify

from .models import Chapter, ChapterWord

ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".webp"}
ALLOWED_TYPES = {"application/pdf", "image/png", "image/jpeg", "image/webp"}


class UploadValidationError(ValueError):
    pass


def validate_upload(upload):
    if not upload:
        raise UploadValidationError("Choose a PDF or image file.")
    name = (upload.name or "").lower()
    extension = "." + name.rsplit(".", 1)[-1] if "." in name else ""
    content_type = (getattr(upload, "content_type", "") or "").lower()
    if extension not in ALLOWED_EXTENSIONS and content_type not in ALLOWED_TYPES:
        raise UploadValidationError("Only PDF, PNG, JPG and WebP files are allowed.")
    if upload.size > settings.MAX_UPLOAD_BYTES:
        raise UploadValidationError(f"Files must be smaller than {settings.MAX_UPLOAD_MB} MB.")
    if getattr(settings, "VIRUS_SCAN_MODE", "stub") == "reject":
        raise UploadValidationError("The file failed the security scan.")
    return upload


def sync_chapter_words(chapter, text=None):
    text = clean_text(text if text is not None else chapter.extracted_text)
    chapter.extracted_text = text
    chapter.word_count = len(split_words(text))
    structure = chapter.structure_json or {}
    complexity = max(1, len(structure.get("key_terms", [])) // 2)
    chapter.est_minutes = estimate_study_minutes(chapter.word_count, chapter.class_level, complexity)["total"]
    chapter.save(update_fields=["extracted_text", "word_count", "est_minutes", "updated_at"])
    chapter.words.all().delete()
    position = 0
    for index, token in enumerate(split_words(text)):
        start = text.find(token, position)
        end = start + len(token) if start >= 0 else position + len(token)
        position = end
        ChapterWord.objects.create(
            chapter=chapter,
            index=index,
            text=token,
            syllables=syllabify(token.strip(".,!?")),
            start_char=max(0, start),
            end_char=end,
        )
    return chapter


def create_chapter_from_upload(user, upload, title=None, language=None, subject=None, class_level=None, source=None, source_reference=""):
    validate_upload(upload)
    extracted = get_service("ocr").extract(upload, upload.name)
    chapter = Chapter.objects.create(
        owner=user,
        source=source or Chapter.Source.OWN_UPLOAD,
        source_reference=source_reference,
        title=title or extracted["structure"]["headings"][0] or upload.name,
        language=language or user.language,
        subject=subject or "Science",
        class_level=class_level or user.class_level or 5,
        page_files=[{"name": upload.name, "size": upload.size}],
        structure_json=extracted["structure"],
        status=Chapter.Status.READY,
    )
    return sync_chapter_words(chapter, extracted["text"])
