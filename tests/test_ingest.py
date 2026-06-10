import unittest

from noveltech.ingest import extract_concepts, extract_story_seed


class IngestTests(unittest.TestCase):
    def test_extract_concepts_finds_definition_like_paragraphs(self) -> None:
        text = """
        Cache locality:

        Cache locality is the tendency of programs to reuse nearby memory.
        It matters because processors can fetch nearby memory faster.

        Noise.
        """

        concepts = extract_concepts(text, limit=2)

        self.assertTrue(concepts)
        self.assertEqual(concepts[0].title, "Cache Locality")
        self.assertIn("cache", concepts[0].keywords)

    def test_extract_story_seed_uses_fields(self) -> None:
        seed = extract_story_seed(
            """
            Title: The Glass Terminal
            Protagonist: Ren
            Setting: a city of transparent machines
            Tone: brisk and strange
            Premise: Ren follows a failing signal.
            """
        )

        self.assertEqual(seed.title, "The Glass Terminal")
        self.assertEqual(seed.protagonist, "Ren")
        self.assertIn("transparent", seed.setting)


if __name__ == "__main__":
    unittest.main()
