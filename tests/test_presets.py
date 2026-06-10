import unittest

from noveltech.presets import get_public_novel, public_novel_choices


class PresetTests(unittest.TestCase):
    def test_sherlock_preset_is_available(self) -> None:
        seed = get_public_novel("sherlock-holmes")

        self.assertEqual(seed.title, "Sherlock Holmes")
        self.assertIn("investigator", seed.protagonist)

    def test_public_novel_choices_are_sorted_by_title(self) -> None:
        titles = [seed.title for _, seed in public_novel_choices()]

        self.assertEqual(titles, sorted(titles))


if __name__ == "__main__":
    unittest.main()
