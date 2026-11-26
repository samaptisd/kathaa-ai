import re

from django.conf import settings

from accounts.models import UserSettings

VOWELS = set("aeiouy")
COMMON_SYLLABLES = {
    "photosynthesis": "pho-to-syn-the-sis",
    "chlorophyll": "chlo-ro-phyll",
    "stomata": "sto-ma-ta",
    "sunlight": "sun-light",
    "water": "wa-ter",
    "colour": "co-lour",
    "color": "co-lor",
    "prepare": "pre-pare",
    "process": "pro-cess",
    "minutes": "mi-nutes",
}


def clean_text(text):
    return re.sub(r"[ \t]+", " ", (text or "").replace("\r\n", "\n").replace("\r", "\n")).strip()


def split_words(text):
    return [match.group(0) for match in re.finditer(r"[^\W\d_]+(?:['’-][^\W\d_]+)*", text or "", re.UNICODE)]


def syllabify(word):
    raw = (word or "").strip()
    if not raw:
        return ""
    key = re.sub(r"[^\w]", "", raw.lower())
    if key in COMMON_SYLLABLES:
        return COMMON_SYLLABLES[key]
    if len(key) <= 4:
        return key
    parts = []
    current = ""
    for index, char in enumerate(key):
        previous = key[index - 1] if index else ""
        following = key[index + 1] if index + 1 < len(key) else ""
        if (
            index > 0
            and char not in VOWELS
            and previous in VOWELS
            and following in VOWELS
            and len(current) > 1
        ):
            parts.append(current[:-1])
            current = current[-1]
        current += char
    if current:
        parts.append(current)
    if len(parts) == 1 and len(key) > 8:
        midpoint = len(key) // 2
        parts = [key[:midpoint], key[midpoint:]]
    return "-".join(part for part in parts if part)


def estimate_study_minutes(word_count, class_level=5, complexity=1):
    wpm = {4: 14, 5: 16, 6: 18, 7: 20, 8: 22}.get(int(class_level or 5), 16)
    reading = max(1, int(word_count or 0) // wpm + (1 if (word_count or 0) % wpm else 0))
    explain = max(2, -(-int(word_count or 0) // 45) + 2 + int(complexity or 1))
    quiz = max(2, -(-int(word_count or 0) // 70) + 1)
    practice = 3
    return {
        "reading": reading,
        "explain": explain,
        "quiz": quiz,
        "practice": practice,
        "total": reading + explain + quiz + practice,
    }


def get_user_settings(user):
    if user is None or not getattr(user, "is_authenticated", False):
        return None
    try:
        return UserSettings.objects.get(user=user)
    except UserSettings.DoesNotExist:
        return None


def split_money(amount, rate=None):
    from decimal import Decimal, ROUND_HALF_UP

    value = Decimal(str(amount))
    tutor_rate = Decimal(str(rate if rate is not None else settings.TUTOR_ROYALTY_RATE))
    tutor = (value * tutor_rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    platform = (value - tutor).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return tutor, platform
