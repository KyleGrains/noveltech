import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from noveltech.reader import (
    create_fusion_plan,
    create_fusion_plan_from_paths,
    create_fusion_plan_from_sources,
    create_reading_plan,
    create_reading_plan_from_paths,
    extract_novel_passages,
    extract_technical_passages,
    strip_gutenberg_boilerplate,
    trim_to_words,
)
from noveltech.read_render import render_reading_plan_markdown


class ReaderTests(unittest.TestCase):
    def test_strip_gutenberg_boilerplate(self) -> None:
        text = """
        header
        *** START OF THE PROJECT GUTENBERG EBOOK SAMPLE ***
        real story
        *** END OF THE PROJECT GUTENBERG EBOOK SAMPLE ***
        footer
        """

        self.assertEqual(strip_gutenberg_boilerplate(text), "real story")

    def test_extract_novel_passages_preserves_order(self) -> None:
        text = """
        First scene opens with a visitor at the door and a difficult question.

        Second scene follows the clue through the street and into a quiet room.

        Third scene changes the meaning of the first clue.
        """

        passages = extract_novel_passages(text, count=2, words_per_passage=40)

        self.assertEqual(len(passages), 2)
        self.assertIn("First scene", passages[0].text)
        self.assertIn("Third scene", passages[1].text)

    def test_trim_to_words_preserves_paragraph_breaks(self) -> None:
        text = "First paragraph stays separate.\n\nSecond paragraph stays separate."

        trimmed = trim_to_words(text, max_words=20)

        self.assertEqual(trimmed, "First paragraph stays separate.\n\nSecond paragraph stays separate.")

    def test_extract_technical_passages_uses_source_order(self) -> None:
        text = """
        ioctl

        Most drivers need a control path beyond read and write.

        Blocking I/O

        Blocking I/O waits until a device can make progress.
        """

        passages = extract_technical_passages(text, count=2, words_per_passage=40)

        self.assertEqual([passage.title for passage in passages], ["ioctl", "Blocking I/O"])

    def test_create_reading_plan_and_render(self) -> None:
        novel = """
        A visitor arrived at Baker Street with mud on his boots and a story he did
        not quite believe himself.

        Holmes listened without moving, except for one hand that marked the rhythm
        of the facts on the arm of the chair.
        """
        technical = """
        ioctl

        Most drivers need a control path beyond read and write.
        """

        plan = create_reading_plan(
            novel_text=novel,
            technical_text=technical,
            novel_title="Sample Holmes",
            technical_title="Sample Driver Notes",
            sessions=1,
        )
        markdown = render_reading_plan_markdown(plan)

        self.assertIn("First Source Passage", markdown)
        self.assertIn("Second Source Passage", markdown)
        self.assertIn("Sample Holmes + Sample Driver Notes", markdown)

    def test_create_generic_fusion_plan(self) -> None:
        plan = create_fusion_plan(
            source_a_text="First source paragraph with enough words to be kept.",
            source_b_text="Second source paragraph with enough words to be kept.",
            source_a_title="Notebook A",
            source_b_title="Notebook B",
            sessions=1,
            source_a_label="Fiction",
            source_b_label="Systems",
        )
        markdown = render_reading_plan_markdown(plan)

        self.assertIn("Fiction track", markdown)
        self.assertIn("Systems track", markdown)
        self.assertIn("Notebook A + Notebook B", markdown)

    def test_create_reading_plan_from_paths(self) -> None:
        with TemporaryDirectory() as temp_dir:
            base = Path(temp_dir)
            novel = base / "novel.txt"
            technical = base / "technical.txt"
            novel.write_text("A clue appears.\n\nA second clue follows.", encoding="utf-8")
            technical.write_text("Events\n\nAn event loop waits and dispatches work.", encoding="utf-8")

            plan = create_reading_plan_from_paths(novel, technical, sessions=1)

            self.assertEqual(len(plan.sessions), 1)

    def test_create_generic_fusion_plan_from_paths(self) -> None:
        with TemporaryDirectory() as temp_dir:
            base = Path(temp_dir)
            source_a = base / "a.txt"
            source_b = base / "b.txt"
            source_a.write_text("First source has enough words to survive filtering.", encoding="utf-8")
            source_b.write_text("Second source has enough words to survive filtering.", encoding="utf-8")

            plan = create_fusion_plan_from_paths(source_a, source_b, sessions=1)

            self.assertEqual(plan.source_a_label, "Source A")
            self.assertEqual(plan.source_b_label, "Source B")

    def test_create_generic_fusion_plan_from_sources_accepts_html(self) -> None:
        with TemporaryDirectory() as temp_dir:
            base = Path(temp_dir)
            source_a = base / "story.txt"
            source_b = base / "interrupts.html"
            source_a.write_text(
                "A lighter reading passage gives the reader a place to rest before returning.",
                encoding="utf-8",
            )
            source_b.write_text(
                """
                <html><body>
                  <h1>Interrupts</h1>
                  <p>Interrupts allow embedded software to react when asynchronous hardware events occur.</p>
                </body></html>
                """,
                encoding="utf-8",
            )

            plan = create_fusion_plan_from_sources(
                source_a,
                source_b,
                sessions=1,
                source_a_label="Light",
                source_b_label="Embedded",
            )

            self.assertEqual(plan.source_a_label, "Light")
            self.assertEqual(plan.source_b_label, "Embedded")
            self.assertIn("Interrupts", plan.sessions[0].technical.text)


if __name__ == "__main__":
    unittest.main()
