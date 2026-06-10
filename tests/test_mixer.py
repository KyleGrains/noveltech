import unittest

from noveltech.ingest import extract_concepts, extract_story_seed
from noveltech.mixer import mix_books
from noveltech.render import render_markdown


class MixerTests(unittest.TestCase):
    def test_mix_books_creates_requested_chapters(self) -> None:
        concepts = extract_concepts(
            """
            Invariants:

            An invariant is a promise that must stay true during execution.
            It helps programmers detect broken assumptions.
            """,
            limit=1,
        )
        seed = extract_story_seed("Title: Signal House\nProtagonist: Ada\n")

        book = mix_books(concepts, seed, chapter_count=3)

        self.assertEqual(len(book.scenes), 3)
        self.assertEqual(book.scenes[0].concept.title, "Invariants")

    def test_render_markdown_contains_story_and_checks(self) -> None:
        concepts = extract_concepts(
            """
            Backpressure:

            Backpressure means slowing producers when consumers cannot keep up.
            It prevents overload.
            """,
            limit=1,
        )
        seed = extract_story_seed("Title: The Queue Gate\nProtagonist: Jo\n")
        book = mix_books(concepts, seed, chapter_count=1)
        markdown = render_markdown(book)

        self.assertIn("# The Queue Gate: A Learning Remix", markdown)
        self.assertIn("Quick Check", markdown)
        self.assertIn("Backpressure", markdown)


if __name__ == "__main__":
    unittest.main()
