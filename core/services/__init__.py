from django.conf import settings

from .llm import RealLlmService, StubLlmService
from .ocr import RealOcrService, StubOcrService
from .stt import RealSttAlignService, StubSttAlignService
from .tts import RealTtsService, StubTtsService
from .vision import RealVisionGradeService, StubVisionGradeService

REGISTRY = {
    "ocr": {"stub": StubOcrService, "real": RealOcrService},
    "stt": {"stub": StubSttAlignService, "real": RealSttAlignService},
    "tts": {"stub": StubTtsService, "real": RealTtsService},
    "llm": {"stub": StubLlmService, "real": RealLlmService},
    "vision": {"stub": StubVisionGradeService, "real": RealVisionGradeService},
}

SETTING_NAMES = {
    "ocr": "OCR_PROVIDER",
    "stt": "STT_PROVIDER",
    "tts": "TTS_PROVIDER",
    "llm": "LLM_PROVIDER",
    "vision": "VISION_PROVIDER",
}


def get_service(name):
    provider = getattr(settings, SETTING_NAMES[name], "stub")
    service_class = REGISTRY[name].get(provider, StubOcrService if name == "ocr" else REGISTRY[name]["stub"])
    return service_class()
