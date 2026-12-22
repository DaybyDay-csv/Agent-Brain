import unittest

from provider import cost_minor, endpoint


class ProviderTests(unittest.TestCase):
    def test_endpoint_policy(self):
        allowed = ["api.example.invalid"]
        self.assertEqual(endpoint("https://api.example.invalid/v1/chat", allowed), "https://api.example.invalid/v1/chat")
        for value in (
            "http://api.example.invalid/v1/chat",
            "https://user@api.example.invalid/v1/chat",
            "https://other.example.invalid/v1/chat",
            "https://api.example.invalid/v1/chat#fragment",
        ):
            with self.assertRaises(ValueError):
                endpoint(value, allowed)

    def test_price_and_cost_validation(self):
        prices = {"input_minor_per_million": 100, "output_minor_per_million": 200}
        self.assertEqual(cost_minor(1_000_000, 1_000_000, prices), 300)
        for value in (-1, float("nan"), True, "1"):
            with self.assertRaises(ValueError):
                cost_minor(1, 1, {"input_minor_per_million": value, "output_minor_per_million": 1})


if __name__ == "__main__":
    unittest.main()
