import unittest

from hive.tools import ToolError, calculate, select_tool, sort_words, text_stats


class CalculateTests(unittest.TestCase):
    def test_basic_arithmetic(self):
        self.assertEqual(calculate("12 * (3 + 4)"), 84)
        self.assertEqual(calculate("2 ** 10"), 1024)
        self.assertEqual(calculate("7 // 2"), 3)

    def test_strips_natural_language_prefix(self):
        self.assertEqual(calculate("compute 6 * 7"), 42)
        self.assertEqual(calculate("What is 9 - 4?"), 5)

    def test_rejects_names_and_calls(self):
        with self.assertRaises(ToolError):
            calculate("__import__('os').system('echo hi')")
        with self.assertRaises(ToolError):
            calculate("open('secret.txt')")

    def test_rejects_empty_expression(self):
        with self.assertRaises(ToolError):
            calculate("   ")

    def test_rejects_unsupported_syntax(self):
        with self.assertRaises(ToolError):
            calculate("[1, 2, 3]")


class TextToolTests(unittest.TestCase):
    def test_text_stats(self):
        stats = text_stats("the quick brown fox jumps over the lazy dog")
        self.assertEqual(stats["words"], 9)
        self.assertEqual(stats["unique_words"], 8)
        self.assertEqual(stats["longest_word"], "quick")

    def test_text_stats_empty(self):
        stats = text_stats("")
        self.assertEqual(stats["words"], 0)
        self.assertEqual(stats["longest_word"], "")

    def test_sort_words_is_unique_and_ordered(self):
        self.assertEqual(sort_words("b a c a"), ["a", "b", "c"])


class SelectToolTests(unittest.TestCase):
    def test_routes_arithmetic(self):
        self.assertEqual(select_tool("compute 3 * 8").name, "calculate")

    def test_routes_stats(self):
        self.assertEqual(select_tool("count the words in 'hello there'").name, "text_stats")

    def test_routes_sorting(self):
        self.assertEqual(select_tool("sort the words alphabetically").name, "sort_words")

    def test_unmatched_returns_none(self):
        self.assertIsNone(select_tool("book a flight to Oslo"))


if __name__ == "__main__":
    unittest.main()
