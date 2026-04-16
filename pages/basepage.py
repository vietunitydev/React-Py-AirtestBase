from airtest.core.api import ST, wait, touch, exists, snapshot, log, keyevent, text, sleep, TargetNotFoundError
from airtest.core.api import Template
from configs.settings import (
    DEFAULT_THRESHOLD,
    TIMEOUT,
    CLEAR_TEXT_KEYEVENT_COUNT,
    CLEAR_INPUT_PRE_TYPE_DELAY_SECONDS,
)


class BasePage:
    """Base class cung cấp các helper method chung cho tất cả Page Objects."""

    def __init__(self) -> None:
        ST.THRESHOLD = DEFAULT_THRESHOLD

    def wait_and_click(self, template: Template, msg: str = "") -> None:
        """Chờ element xuất hiện rồi click, kèm logging."""
        try:
            wait(template, timeout=TIMEOUT)
            touch(template)
            if msg:
                log(f"Clicked: {msg}")
        except TargetNotFoundError:
            snapshot(msg=f"Error: Failed to click {msg}")
            raise Exception(f"Element not found: {msg}")

    def clear_and_input(self, template: Template, text_content: str, msg: str = "") -> None:
        """Click field, xoá text cũ, sau đó nhập text mới."""
        self.wait_and_click(template)
        sleep(CLEAR_INPUT_PRE_TYPE_DELAY_SECONDS)
        # Android: xoá ký tự bằng KEYCODE_DEL
        for _ in range(CLEAR_TEXT_KEYEVENT_COUNT):
            keyevent("KEYCODE_DEL")
        text(text_content, enter=True)
        if msg:
            log(f"Typed into {msg}: {text_content}")

    def check_multiple_elements(self, main_element: Template, *other_elements: Template):
        """Kiểm tra main element và tất cả other elements có tồn tại không.

        Returns:
            tuple[pos | False, bool]: vị trí của main element và bool tất cả có tồn tại.
        """
        pos_main = exists(main_element)
        if pos_main:
            all_exist = all(exists(el) for el in other_elements)
            if all_exist:
                log("check_multiple_elements: all elements found")
                return pos_main, True
        log("check_multiple_elements: not all elements found")
        return pos_main, False