from .base_page import BasePage
from .ready_page import ReadyPage


class PreparingPage(BasePage):
    """Step 6a: the "preparing your coffee" animation. It moves on by itself when the coffee is ready."""

    # --- Actions -------------------------------------------------------------

    def wait_until_ready(self, timeout_ms: int = 15_000) -> ReadyPage:
        self.page.wait_for_url(ReadyPage.url_pattern, timeout=timeout_ms)
        return ReadyPage(self.page, self.base_url)
