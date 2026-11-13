import unittest

def is_quota_error(error):
    error_text = str(error)
    return (
        "429" in error_text
        or "rate limit" in error_text.lower()
        or "quota" in error_text.lower()
        or "credit_balance_exhausted" in error_text
        or "free-models-per-day" in error_text
    )

class QuotaFallbackDetectionTests(unittest.TestCase):
    def test_openrouter_daily_limit(self):
        self.assertTrue(is_quota_error(
            "429 free-models-per-day"
        ))

    def test_openai_credit_exhaustion(self):
        self.assertTrue(is_quota_error(
            "credit_balance_exhausted"
        ))

    def test_rate_limit(self):
        self.assertTrue(is_quota_error(
            "Rate limit exceeded"
        ))

    def test_unrelated_error_is_not_quota_error(self):
        self.assertFalse(is_quota_error(
            "Connection timed out"
        ))

if __name__ == "__main__":
    unittest.main(verbosity=2)
