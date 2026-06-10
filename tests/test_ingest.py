import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from noveltech.ingest import clean_pdf_text, extract_concepts, extract_story_seed, read_source_text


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

    def test_heading_led_sections_are_preferred_in_order(self) -> None:
        text = """
        ioctl

        Most drivers need a way to control hardware beyond reading and writing.

        Choosing the ioctl Commands

        Before writing code for ioctl, choose command numbers that avoid
        accidental collisions with other devices.
        """

        concepts = extract_concepts(text, limit=2)

        self.assertEqual([concept.title for concept in concepts], ["ioctl", "Choosing The ioctl Commands"])

    def test_code_lines_are_not_section_headings(self) -> None:
        text = """
        case SCULL_IOCRESET:

        scull_quantum = SCULL_QUANTUM;

        Blocking I/O

        A blocking operation waits until the device can make progress.
        """

        concepts = extract_concepts(text, limit=1)

        self.assertEqual(concepts[0].title, "Blocking I/O")

    def test_inline_pdf_headings_are_detected(self) -> None:
        text = """
        ioctl Most drivers need a way to control hardware beyond reading and writing.

        Choosing the ioctl Commands Before writing code for ioctl, choose command
        numbers that avoid accidental collisions.
        """

        concepts = extract_concepts(text, limit=2)

        self.assertEqual([concept.title for concept in concepts], ["ioctl", "Choosing The ioctl Commands"])

    def test_clean_pdf_text_removes_layout_noise(self) -> None:
        text = """
        ,ch06.8719 Page 135 Friday, January 21, 2005 10:44 AM
        Real line
        This is the Title of the Book, eMatter Edition
        Copyright © 2005 O'Reilly & Associates, Inc. All rights reserved.
        136 | Chapter 6: Advanced Char Driver Operations
        ioctl | 137
        135
        """

        cleaned = clean_pdf_text(text)

        self.assertIn("Real line", cleaned)
        self.assertNotIn("ch06", cleaned)
        self.assertNotIn("Title of the Book", cleaned)
        self.assertNotIn("Chapter 6", cleaned)
        self.assertNotIn("ioctl | 137", cleaned)

    def test_read_source_text_reads_plain_text(self) -> None:
        with TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "source.txt"
            path.write_text("hello source", encoding="utf-8")

            self.assertEqual(read_source_text(path), "hello source")


if __name__ == "__main__":
    unittest.main()
