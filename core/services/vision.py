class _BaseVisionGradeService:
    def grade(self, image, questions=None, language="en"):
        raise NotImplementedError


class StubVisionGradeService(_BaseVisionGradeService):
    name = "stub"

    def grade(self, image, questions=None, language="en"):
        return {
            "steps": [
                {
                    "label": "Syllables: pho-to-syn-the-sis",
                    "mark": "correct",
                    "note": "Correct",
                },
                {
                    "label": 'Spelling: "clorofil"',
                    "mark": "wrong",
                    "note": "Should be chlorophyll",
                },
                {
                    "label": "Label for stomata",
                    "mark": "partial",
                    "note": "Practice",
                },
                {
                    "label": "Three needs of a plant",
                    "mark": "correct",
                    "note": "Correct",
                },
            ],
            "errors": [
                {"word": "chlorophyll", "kind": "spelling", "heard": "clorofil"},
                {"word": "stomata", "kind": "missing_label"},
            ],
            "score": 2,
            "out_of": 4,
            "spoken_feedback": "Good work. Check chlorophyll spelling and label stomata.",
        }


class RealVisionGradeService(_BaseVisionGradeService):
    name = "real"

    def grade(self, image, questions=None, language="en"):
        raise NotImplementedError("Configure a vision grading provider and implement RealVisionGradeService.grade")
