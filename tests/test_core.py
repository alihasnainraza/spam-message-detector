import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from spam_detector.core import detect  # noqa: E402


class TestDetect(unittest.TestCase):
    def test_prize_scam_is_spam(self):
        result = detect(
            "Congratulations! You have won Rs 500000 in our lottery. "
            "Click here to claim your prize now!!!")
        self.assertEqual(result.label, "spam")
        self.assertGreaterEqual(result.score, 50)

    def test_normal_message_is_safe(self):
        result = detect(
            "Assalamualaikum Ali, kal university mein class 9 baje "
            "hai, notes le aana.")
        self.assertEqual(result.label, "safe")
        self.assertLess(result.score, 25)

    def test_otp_scam_is_spam(self):
        result = detect(
            "URGENT: your account will be blocked. Verify your "
            "account at www.example.com and share your OTP code.")
        self.assertEqual(result.label, "spam")

    def test_single_weak_signal_is_not_spam(self):
        result = detect("This is urgent, please call me when free.")
        self.assertNotEqual(result.label, "spam")

    def test_reasons_explain_the_score(self):
        result = detect("You have won a jackpot, act now!")
        self.assertTrue(any("you have won" in r for r in result.reasons))

    def test_safe_message_says_no_signals(self):
        result = detect("See you at the library after lunch.")
        self.assertEqual(result.reasons, ["no spam signals found"])
        self.assertEqual(result.score, 0)

    def test_score_never_exceeds_100(self):
        result = detect(
            "CONGRATULATIONS YOU HAVE WON FREE MONEY LOTTERY JACKPOT "
            "CLICK HERE ACT NOW!!! www.a.com www.b.com $99999")
        self.assertLessEqual(result.score, 100)

    def test_shouting_adds_points(self):
        quiet = detect("please check this offer today")
        loud = detect("PLEASE CHECK THIS OFFER TODAY")
        self.assertGreater(loud.score, quiet.score)

    def test_link_adds_points(self):
        plain = detect("check this page please")
        linked = detect("check this page please www.example.com")
        self.assertGreater(linked.score, plain.score)

    def test_empty_message_raises(self):
        with self.assertRaises(ValueError):
            detect("   ")

    def test_to_dict_shape(self):
        data = detect("hello friend").to_dict()
        self.assertEqual(set(data),
                         {"message", "score", "label", "reasons"})


if __name__ == "__main__":
    unittest.main()
