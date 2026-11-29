VOICES = {
    "bn": [("bn-IN", "Bengali voice"), ("bn-BD", "Bengali voice (BD)")],
    "hi": [("hi-IN", "Hindi voice")],
    "en": [("en-IN", "English voice (India)"), ("en-US", "English voice")],
}

GREETINGS = {
    "bn": "চলো অধ্যায় ১ শুরু করি। আজ শিখব sunlight and sugar। আনুমানিক সময়: {minutes} মিনিট।",
    "hi": "चलो अध्याय १ शुरू करें। आज सीखेंगे sunlight and sugar। अनुमानित समय: {minutes} मिनट।",
    "en": "Let's start Chapter 1. Today we'll learn about sunlight and sugar. Estimated time: {minutes} minutes.",
}


class _BaseTtsService:
    def speak(self, text, language="en"):
        raise NotImplementedError

    def greeting(self, chapter_title, minutes, language="en"):
        raise NotImplementedError


class StubTtsService(_BaseTtsService):
    name = "stub"

    def speak(self, text, language="en"):
        return {"text": text, "language": language, "voice": VOICES.get(language, VOICES["en"])[0][0], "provider": "stub"}

    def greeting(self, chapter_title, minutes, language="en"):
        template = GREETINGS.get(language, GREETINGS["en"])
        return self.speak(template.format(minutes=minutes), language)


class RealTtsService(_BaseTtsService):
    name = "real"

    def speak(self, text, language="en"):
        raise NotImplementedError("Configure a TTS provider and implement RealTtsService.speak")

    def greeting(self, chapter_title, minutes, language="en"):
        raise NotImplementedError("Configure a TTS provider and implement RealTtsService.greeting")
