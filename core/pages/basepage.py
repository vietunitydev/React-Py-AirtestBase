from airtest.core.api import ST, wait, touch, exists, snapshot, log, keyevent, text, sleep, TargetNotFoundError
from airtest.core.api import Template
from core.configs.settings import (
    DEFAULT_THRESHOLD,
    TIMEOUT,
    CLEAR_TEXT_KEYEVENT_COUNT,
    CLEAR_INPUT_PRE_TYPE_DELAY_SECONDS,
)


class BasePage:
    """Base class providing common helper methods for all Page Objects."""

    def __init__(self) -> None:
        ST.THRESHOLD = DEFAULT_THRESHOLD

    def wait_and_click(self, template: Template, msg: str = "") -> None:
        """Wait for an element to appear and then click it, with logging."""
        try:
            wait(template, timeout=TIMEOUT)
            touch(template)
            if msg:
                log(f"Clicked: {msg}")
        except TargetNotFoundError:
            snapshot(msg=f"Error: Failed to click {msg}")
            raise Exception(f"Element not found: {msg}")

    def clear_and_input(self, template: Template, text_content: str, msg: str = "") -> None:
        """Click on a field, clear existing text, and type new text."""
        self.wait_and_click(template)
        sleep(CLEAR_INPUT_PRE_TYPE_DELAY_SECONDS)
        # Android: delete characters using KEYCODE_DEL
        for _ in range(CLEAR_TEXT_KEYEVENT_COUNT):
            keyevent("KEYCODE_DEL")
        text(text_content, enter=True)
        if msg:
            log(f"Typed into {msg}: {text_content}")

    def check_multiple_elements(self, main_element: Template, *other_elements: Template):
        """Check if the main element and all other elements exist.

        Returns:
            tuple[pos | False, bool]: position of the main element and a boolean indicating if all exist.
        """
        pos_main = exists(main_element)
        if pos_main:
            all_exist = all(exists(el) for el in other_elements)
            if all_exist:
                log("check_multiple_elements: all elements found")
                return pos_main, True
        log("check_multiple_elements: not all elements found")
        return pos_main, False