import json
from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase

from .views import SIGN_MAP, _text_to_signs


class MotionLibraryTests(SimpleTestCase):
    def test_clips_cover_demo_and_have_active_hands(self):
        path = Path(settings.BASE_DIR) / "static/js/sign-motion.js"
        clips = json.loads(path.read_text().split("const SIGN_MOTION = ")[1].strip().rstrip(";"))
        self.assertEqual(set(clips), set().union(*SIGN_MAP.values()))
        for word, clip in clips.items():
            with self.subTest(word=word):
                frames = clip["frames"]
                self.assertEqual(len(frames), 30)
                self.assertIn(clip["preview"], range(len(frames)))
                self.assertTrue(all(len(f) == 47*3 and all(type(n) is int for n in f)
                                    for f in frames))
                self.assertGreater(len({tuple(f[78:]) for f in frames}), 5)
                for f in frames:
                    self.assertNotEqual(f[78:81], f[105:108])
        for frame in clips["DOCTOR"]["frames"][9:18]:
            gap = sum((frame[15+i] - frame[114+i])**2 for i in range(3))**.5
            self.assertAlmostEqual(gap, 76, delta=2)

    def test_phrases_preserve_unknown_words(self):
        self.assertEqual(_text_to_signs("Hello! Thank you, doctor."),
                         ["HELLO", "THANK_YOU", "DOCTOR"])
        self.assertEqual(_text_to_signs("Where is the doctor? Please wait"),
                         ["WHERE", "DOCTOR", "PLEASE", "WAIT"])
        self.assertEqual(_text_to_signs("I need help now"), ["I", "NEED", "HELP", "NOW"])
