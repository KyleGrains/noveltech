import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from noveltech.sources import load_source, parse_html_text


class SourceTests(unittest.TestCase):
    def test_parse_html_text_keeps_main_text_and_title(self) -> None:
        parsed = parse_html_text(
            """
            <html>
              <head><title>Chapter 9: Interrupts</title><script>ignore()</script></head>
                  <body>
                <nav>menu item should not become reading text</nav>
                <main>
                  <h1>Interrupts</h1>
                  <ul><li>Save context</li><li>Run the handler</li></ul>
                  <p>Interrupts let a microcontroller respond to asynchronous events.</p>
                  <p>The CPU can resume previous work after the handler finishes.</p>
                </main>
              </body>
            </html>
            """
        )

        self.assertEqual(parsed.title, "Chapter 9: Interrupts")
        self.assertIn("# Interrupts", parsed.text)
        self.assertIn("- Save context", parsed.text)
        self.assertIn("Interrupts let a microcontroller", parsed.text)
        self.assertIn("resume previous work", parsed.text)
        self.assertNotIn("menu item", parsed.text)
        self.assertNotIn("ignore", parsed.text)

    def test_load_source_reads_local_html(self) -> None:
        with TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "interrupts.html"
            path.write_text(
                """
                <html><body>
                  <h1>Interrupts</h1>
                  <p>This paragraph has enough words to become a readable source chunk.</p>
                </body></html>
                """,
                encoding="utf-8",
            )

            source = load_source(path)

            self.assertEqual(source.source_type, "html")
            self.assertEqual(source.title, "Interrupts")
            self.assertIn("readable source chunk", source.text)


if __name__ == "__main__":
    unittest.main()
