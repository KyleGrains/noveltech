import unittest

from noveltech.html_render import render_reading_plan_html, render_text_blocks
from noveltech.models import Passage, ReadingPlan, ReadingSession, ReviewPrompt


class HtmlRenderTests(unittest.TestCase):
    def test_render_text_blocks_preserves_source_structure(self) -> None:
        html = render_text_blocks(
            """
            # Interrupts

            Interrupts let a microcontroller react to hardware events.

            - Save context
            - Run the handler

            ```text
            void TIM3_IRQHandler(void)
            {
                TIM3->SR = 0;
            }
            ```
            """
        )

        self.assertIn("<h4>Interrupts</h4>", html)
        self.assertIn("<p>Interrupts let a microcontroller", html)
        self.assertIn("<li>Save context</li>", html)
        self.assertIn("<pre><code>void TIM3_IRQHandler", html)

    def test_render_reading_plan_html_uses_separate_track_panels(self) -> None:
        plan = ReadingPlan(
            title="Light + Embedded",
            novel_title="Light Source",
            technical_title="Interrupts",
            source_a_label="Light",
            source_b_label="Embedded",
            sessions=(
                ReadingSession(
                    number=1,
                    novel=Passage("Scene", "First paragraph.\n\nSecond paragraph.", 0, 50),
                    technical=Passage("Interrupts", "# Interrupts\n\nInterrupts are events.", 0, 50),
                    bridge="Bridge text.",
                    novel_guide="Novel note.",
                    technical_guide="Technical note.",
                    checks=(ReviewPrompt("source-b", "What is an interrupt?"),),
                ),
            ),
        )

        html = render_reading_plan_html(plan)

        self.assertIn('class="tracks"', html)
        self.assertIn("<h3>Light Passage</h3>", html)
        self.assertIn("<h3>Embedded Passage</h3>", html)
        self.assertIn("<p>First paragraph.</p>", html)
        self.assertIn("<p>Second paragraph.</p>", html)


if __name__ == "__main__":
    unittest.main()
