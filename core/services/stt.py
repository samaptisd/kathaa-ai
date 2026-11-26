from ..utils import split_words

HARD_WORDS = {"photosynthesis", "chlorophyll", "stomata", "chlorophyll.", "photosynthesis."}
HEARD_MAP = {
    "photosynthesis": "photo-synthesis",
    "chlorophyll": "clorofil",
    "stomata": "stomata?",
}


class _BaseSttAlignService:
    def align(self, expected_words, language="en", attempt_no=1, audio_bytes=None):
        raise NotImplementedError


class StubSttAlignService(_BaseSttAlignService):
    name = "stub"

    def align(self, expected_words, language="en", attempt_no=1, audio_bytes=None):
        words = expected_words if isinstance(expected_words, list) else split_words(expected_words or "")
        aligned_words = []
        for index, word in enumerate(words):
            bare = str(word).strip(".,!?").lower()
            misheard = attempt_no == 1 and bare in HARD_WORDS
            heard = HEARD_MAP.get(bare, word) if misheard else word
            aligned_words.append(
                {
                    "index": index,
                    "expected": word,
                    "heard": heard,
                    "aligned": not misheard,
                    "start": round(index * 0.42, 2),
                    "end": round(index * 0.42 + 0.36, 2),
                }
            )
        return aligned_words


class RealSttAlignService(_BaseSttAlignService):
    name = "real"

    def align(self, expected_words, language="en", attempt_no=1, audio_bytes=None):
        raise NotImplementedError("Configure a word-alignment STT provider and implement RealSttAlignService.align")
