import re

KEY_IDEAS = ["sunlight is the energy", "leaves make sugar", "water and air are ingredients"]

STOP_WORDS = {"a", "an", "and", "are", "the", "in", "is", "of", "or", "to", "with"}

PUNCTUATION = ".,!?;:।،…()[]{}\"'"

CONCEPT_ALIASES = {
    "sunlight": {"sunlight", "sun light", "light", "sun", "সূর্যালোক", "সূর্য", "রোদ", "धूप", "प्रकाश", "सूर्य"},
    "energy": {"energy", "power", "শক্তি", "ऊर्जा", "शक्ति"},
    "leaf": {"leaf", "leaves", "পাতা", "পত্র", "पत्ता", "पत्ते", "पत्ती"},
    "sugar": {"sugar", "food", "চিনি", "শর্করা", "খাদ্য", "चीनी", "शर्करा", "भोजन"},
    "water": {"water", "জল", "পানি", "पानी", "जल"},
    "air": {"air", "বাতাস", "বায়ু", "हवा", "वायु"},
    "photosynthesis": {"photosynthesis", "সালোকসংশ্লেষ", "प्रकाश संश्लेषण"},
    "chlorophyll": {"chlorophyll", "ক্লোরোফিল", "क्लोरोफिल"},
}


def _text_tokens(text):
    return [token for raw in str(text).split() if (token := raw.strip(PUNCTUATION))]


def _has_alias(text, tokens, aliases):
    for alias in aliases:
        alias = alias.lower()
        if " " in alias:
            if alias in text:
                return True
        elif alias in tokens:
            return True
    return False


def _idea_matched(text, tokens, idea):
    normalized = str(idea).lower()
    if normalized in text:
        return True
    content = {token for token in _text_tokens(normalized) if token not in STOP_WORDS and len(token) > 3}
    return bool(content) and len(content & tokens) >= min(2, len(content))


def _term_matched(text, tokens, term):
    normalized = str(term).lower()
    aliases = {normalized} | set(CONCEPT_ALIASES.get(normalized, set()))
    return _has_alias(text, tokens, aliases)

QUIZ_BANK = [
    {
        "prompt": "What do plants need to make their food?",
        "options": ["Moonlight and sand", "Sunlight, water and air", "Only soil", "Only water"],
        "correct_index": 1,
        "concept": "inputs for photosynthesis",
    },
    {
        "prompt": "Which part of the leaf gives it green colour?",
        "options": ["Stomata", "Chlorophyll", "Root", "Stem"],
        "correct_index": 1,
        "concept": "chlorophyll",
    },
    {
        "prompt": "What do leaves make during photosynthesis?",
        "options": ["Sugar", "Sand", "Rain", "Soil"],
        "correct_index": 0,
        "concept": "sugar as plant food",
    },
    {
        "prompt": "How does air enter a leaf?",
        "options": ["Through roots", "Through stomata", "Through flowers", "Through sunlight"],
        "correct_index": 1,
        "concept": "stomata",
    },
]

MATHS_QUIZ_BANK = [
    {
        "prompt": "What is one quarter of 20?",
        "options": ["4", "5", "10", "8"],
        "correct_index": 1,
        "concept": "fractions",
    },
    {
        "prompt": "Which fraction is bigger?",
        "options": ["1/2", "1/4", "1/8", "1/10"],
        "correct_index": 0,
        "concept": "fraction comparison",
    },
    {
        "prompt": "A shop gives 20% off ₹150. What is the discount?",
        "options": ["₹20", "₹30", "₹40", "₹15"],
        "correct_index": 1,
        "concept": "percentage",
    },
    {
        "prompt": "What is 3/4 written as a percentage?",
        "options": ["25%", "50%", "75%", "34%"],
        "correct_index": 2,
        "concept": "fraction to percentage",
    },
]

ANALOGIES = {
    "kitchen": {
        "en": "A leaf is like a small kitchen. Sunlight is the gas flame, water is from the tap, and air is the spice box. The leaf cooks sugar, and that sugar is the plant's food.",
        "bn": "একটি পাতা ছোট রান্নাঘরের মতো। রোদ হলো গ্যাসের শিখা, জল হলো কলের জল এবং বাতাস হলো মশলার বাক্স। পাতা চিনি রান্না করে, আর সেই চিনিই গাছের খাবার।",
        "hi": "पत्ता एक छोटे रसोईघर की तरह है। धूप गैस की लौ है, पानी नल से आता है, और हवा मसाला डिब्बा है। पत्ता चीनी पकाता है, और वही चीनी पौधे का भोजन है।",
    },
    "cricket": {
        "en": "Think of a cricket team. Sunlight is the captain, water and air are the players, and the leaf is the pitch. Together they score sugar for the plant.",
        "bn": "ক্রিকেট দলের কথা ভাবো। রোদ হলো অধিনায়ক, জল ও বাতাস হলো খেলোয়াড়, আর পাতা হলো মাঠ। সব মিলে গাছের জন্য চিনি তৈরি করে।",
        "hi": "क्रिकेट टीम की सोचो। धूप कप्तान है, पानी और हवा खिलाड़ी हैं, और पत्ता मैदान है। मिलकर वे पौधे के लिए चीनी बनाते हैं।",
    },
    "bazaar": {
        "en": "Think of the bazaar. The leaf buys sunlight, water and air, then sells sugar to the plant. Chlorophyll is the shopkeeper in a green coat.",
        "bn": "বাজারের কথা ভাবো। পাতা রোদ, জল ও বাতাস কিনে গাছের কাছে চিনি বেচে। ক্লোরোফিল হলো সবুজ কোট পরা দোকানদার।",
        "hi": "बाज़ार की सोचो। पत्ता धूप, पानी और हवा खरीदकर पौधे को चीनी बेचता है। क्लोरोफिल हरा कोट पहनने वाला दुकानदार है।",
    },
}


class _BaseLlmService:
    def explain(self, chapter_text="", language="en", analogy="kitchen"):
        raise NotImplementedError

    def generate_quiz(self, chapter_text="", key_terms=None, language="en", count=4):
        raise NotImplementedError

    def score_quiz(self, answers=None, questions=None, explanation="", key_terms=None):
        raise NotImplementedError

    def generate_homework(self, missed_words=None, missed_concepts=None, language="en"):
        raise NotImplementedError

    def check_recall(self, transcript="", key_ideas=None, key_terms=None, language="en"):
        raise NotImplementedError


class StubLlmService(_BaseLlmService):
    name = "stub"

    def explain(self, chapter_text="", language="en", analogy="kitchen"):
        body = ANALOGIES.get(analogy, ANALOGIES["kitchen"]).get(language, ANALOGIES["kitchen"]["en"])
        return {
            "title": "What is photosynthesis?",
            "body": body,
            "cards": [
                {"label": "Sunlight", "meaning": "the energy"},
                {"label": "Water + air", "meaning": "the ingredients"},
                {"label": "Sugar", "meaning": "the plant's food"},
            ],
            "followups": ["Explain with cricket", "Explain with the bazaar", "Explain again, slower"],
        }

    def generate_quiz(self, chapter_text="", key_terms=None, language="en", count=4):
        bank = MATHS_QUIZ_BANK if re.search(r"fraction|maths|percentage|बाजार|भाजन", chapter_text or "", re.IGNORECASE) else QUIZ_BANK
        selected = bank[: max(1, min(int(count or 4), len(bank)))]
        return [
            {
                "prompt": question["prompt"],
                "options": question["options"],
                "correct_index": question["correct_index"],
                "concept": question["concept"],
            }
            for question in selected
        ]

    def score_quiz(self, answers=None, questions=None, explanation="", key_terms=None):
        answers = answers or []
        questions = questions or []
        if not answers:
            return {
                "concept": 4,
                "vocabulary": 3,
                "own_words": 1,
                "total": 8,
                "missed_concepts": ["What chlorophyll does in the leaf", "Where the plant takes in air (stomata)"],
                "explanation": "Good work. Review how chlorophyll and stomata help the leaf make food.",
            }
        correct = sum(1 for answer in answers if answer.get("is_correct"))
        total_questions = max(1, len(questions) or len(answers))
        concept = min(5, round((correct / total_questions) * 5))
        text = (explanation or "").lower()
        terms = [str(term).lower() for term in (key_terms or [])]
        vocabulary = min(3, sum(1 for term in terms if term in text))
        word_count = len(re.findall(r"\w+", explanation or ""))
        own_words = 2 if word_count >= 12 else 1 if word_count >= 5 else 0
        missed = [question["concept"] for question, answer in zip(questions, answers) if not answer.get("is_correct")]
        total = concept + vocabulary + own_words
        return {
            "concept": concept,
            "vocabulary": vocabulary,
            "own_words": own_words,
            "total": total,
            "missed_concepts": missed,
            "explanation": "You used the main ideas. Practise the missed concepts once more." if total >= 7 else "Let's revisit the missed ideas with a kitchen example.",
        }

    def generate_homework(self, missed_words=None, missed_concepts=None, language="en"):
        words = list(missed_words or ["photosynthesis"])[:2]
        concepts = list(missed_concepts or ["chlorophyll"])[:2]
        first_word = words[0] if words else "photosynthesis"
        return [
            {
                "prompt": f'Write "{first_word}" and split it into syllables.',
                "target": first_word,
                "kind": "syllables",
            },
            {
                "prompt": f"What does {concepts[0]} do for the leaf?",
                "target": concepts[0],
                "kind": "concept",
            },
            {
                "prompt": "Draw and label how air enters a leaf.",
                "target": "stomata",
                "kind": "diagram",
            },
            {
                "prompt": "Name three things a plant needs to make food.",
                "target": "sunlight",
                "kind": "recall",
            },
        ]

    def check_recall(self, transcript="", key_ideas=None, key_terms=None, language="en"):
        text = (transcript or "").lower()
        words = _text_tokens(text)
        tokens = set(words)
        word_count = len(words)
        ideas = [idea.lower() for idea in (key_ideas or KEY_IDEAS)]
        terms = [term.lower() for term in (key_terms or ["photosynthesis", "chlorophyll", "sunlight"])]

        found_ideas = [idea for idea in ideas if _idea_matched(text, tokens, idea)]
        found_terms = [term for term in terms if _term_matched(text, tokens, term)]
        found_concepts = [name for name, aliases in CONCEPT_ALIASES.items() if _has_alias(text, tokens, aliases)]
        hits = set(found_concepts) | set(found_terms)
        passed = word_count >= 5 and (bool(found_ideas) or len(hits) >= 2)
        missing = [name for name in ("sunlight", "sugar") if name not in hits]
        feedback = (
            "Recall checked. The ideas are in your own words."
            if passed
            else f"Try once more and include {' and '.join(missing or ['the key ideas'])}."
        )
        return {
            "passed": passed,
            "found_ideas": found_ideas,
            "found_terms": found_terms,
            "missing_ideas": [idea for idea in ideas if idea not in found_ideas],
            "word_count": word_count,
            "feedback": feedback,
        }


class RealLlmService(_BaseLlmService):
    name = "real"

    def explain(self, chapter_text="", language="en", analogy="kitchen"):
        raise NotImplementedError("Configure an LLM provider and implement RealLlmService.explain")

    def generate_quiz(self, chapter_text="", key_terms=None, language="en", count=4):
        raise NotImplementedError("Configure an LLM provider and implement RealLlmService.generate_quiz")

    def score_quiz(self, answers=None, questions=None, explanation="", key_terms=None):
        raise NotImplementedError("Configure an LLM provider and implement RealLlmService.score_quiz")

    def generate_homework(self, missed_words=None, missed_concepts=None, language="en"):
        raise NotImplementedError("Configure an LLM provider and implement RealLlmService.generate_homework")

    def check_recall(self, transcript="", key_ideas=None, key_terms=None, language="en"):
        raise NotImplementedError("Configure an LLM provider and implement RealLlmService.check_recall")
