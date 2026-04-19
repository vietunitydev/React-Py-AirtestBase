from airtest.core.api import (
    ST, wait, touch, exists, snapshot, log, keyevent, text, sleep,
    swipe, Template, TargetNotFoundError,
)
from core.configs.settings import (
    DEFAULT_THRESHOLD,
    TIMEOUT,
    CLEAR_TEXT_KEYEVENT_COUNT,
    CLEAR_INPUT_PRE_TYPE_DELAY_SECONDS,
)


class BasePage:
    """Base class providing common helper methods for all Page Objects.

    All page classes (LoginPage, HomePage, …) should inherit from BasePage
    and call ``super().__init__()`` in their own ``__init__``.

    Conventions used throughout:
    - ``template``  : an Airtest ``Template("path/to/image.png")`` object.
    - ``msg``       : a human-readable label used in logs / snapshot names.
    - ``timeout``   : seconds to wait before raising TargetNotFoundError.
    - ``threshold`` : image-matching confidence (0.0 – 1.0).
    """

    def __init__(self) -> None:
        ST.THRESHOLD = DEFAULT_THRESHOLD

    # =========================================================================
    # Touch / Tap
    # =========================================================================

    def touch_template(self, template: Template, msg: str = "") -> None:
        """Single tap on a template immediately (no waiting).

        Use when you are *certain* the element is already visible.
        For elements that may still be loading, prefer ``wait_and_click``.
        """
        touch(template)
        if msg:
            log(f"Touched: {msg}")

    def touch_pos(self, x: int, y: int, msg: str = "") -> None:
        """Single tap at absolute screen coordinates (x, y).

        Useful for tapping positions calculated at runtime (e.g. from exists()).
        """
        touch([x, y])
        if msg:
            log(f"Touched position ({x}, {y}): {msg}")

    def double_touch(self, template: Template, msg: str = "") -> None:
        """Double-tap a template element.

        Internally performs two touch() calls with a short delay in between.
        """
        touch(template)
        sleep(0.1)
        touch(template)
        if msg:
            log(f"Double-touched: {msg}")

    def long_press(self, template: Template, duration: float = 2.0, msg: str = "") -> None:
        """Long-press a template element for *duration* seconds."""
        pos = self._require_exists(template, msg)
        touch(pos, duration=duration)
        if msg:
            log(f"Long-pressed ({duration}s): {msg}")

    # =========================================================================
    # Wait
    # =========================================================================

    def wait_for(
        self,
        template: Template,
        timeout: float = TIMEOUT,
        msg: str = "",
    ):
        """Wait until template appears on screen; raise if timeout exceeded.

        Returns:
            The matched position tuple (x, y) on success.

        Raises:
            Exception: with a snapshot attached when element is not found.
        """
        try:
            pos = wait(template, timeout=timeout)
            if msg:
                log(f"Found: {msg}")
            return pos
        except TargetNotFoundError:
            snapshot(msg=f"wait_for TIMEOUT: {msg or 'unknown'}")
            raise Exception(f"wait_for: Element not found within {timeout}s — {msg}")

    def wait_and_click(
        self,
        template: Template,
        timeout: float = TIMEOUT,
        msg: str = "",
    ) -> None:
        """Wait for an element to appear and then click it.

        Combines ``wait_for`` + ``touch`` in one step.  Automatically takes a
        failure screenshot if the element never appears.
        """
        try:
            wait(template, timeout=timeout)
            touch(template)
            if msg:
                log(f"Clicked: {msg}")
        except TargetNotFoundError:
            snapshot(msg=f"Error: Failed to click — {msg or 'unknown'}")
            raise Exception(f"wait_and_click: Element not found — {msg}")

    # =========================================================================
    # Swipe
    # =========================================================================

    def swipe_up(self, distance: int = 500, duration: float = 0.5) -> None:
        """Swipe upward from the center of the screen.

        Args:
            distance: Pixel distance to travel upward.
            duration: Duration of the swipe in seconds.
        """
        # Use fixed midpoint; adjust if you need dynamic screen size.
        swipe((540, 1200), (540, 1200 - distance), duration=duration)
        log(f"Swiped up {distance}px")

    def swipe_down(self, distance: int = 500, duration: float = 0.5) -> None:
        """Swipe downward from the center of the screen."""
        swipe((540, 700), (540, 700 + distance), duration=duration)
        log(f"Swiped down {distance}px")

    def swipe_left(self, distance: int = 400, duration: float = 0.5) -> None:
        """Swipe leftward (next page / carousel)."""
        swipe((900, 960), (900 - distance, 960), duration=duration)
        log(f"Swiped left {distance}px")

    def swipe_right(self, distance: int = 400, duration: float = 0.5) -> None:
        """Swipe rightward (previous page / drawer open)."""
        swipe((140, 960), (140 + distance, 960), duration=duration)
        log(f"Swiped right {distance}px")

    def swipe_from_to(
        self,
        start: tuple[int, int],
        end: tuple[int, int],
        duration: float = 0.5,
        msg: str = "",
    ) -> None:
        """Generic swipe from an arbitrary start position to an end position.

        Args:
            start: (x, y) start coordinate.
            end:   (x, y) end coordinate.
            duration: Swipe duration in seconds.
        """
        swipe(start, end, duration=duration)
        if msg:
            log(f"Swiped {start} → {end}: {msg}")

    # =========================================================================
    # Exists / Not-Exists checks (non-raising)
    # =========================================================================

    def is_visible(self, template: Template) -> bool:
        """Return True if the template is currently visible, False otherwise.

        This is a *soft* check — it never raises an exception.
        """
        return bool(exists(template))

    def get_position(self, template: Template):
        """Return the (x, y) position of a template, or False if not found.

        Wraps ``airtest.exists()`` for direct position retrieval.
        """
        return exists(template)

    def check_multiple_elements(self, main_element: Template, *other_elements: Template):
        """Check whether the main element and ALL additional elements exist.

        Returns:
            tuple[pos | False, bool]:
                - pos_main : matched position of main_element (False if missing)
                - all_exist: True only when every element was found
        """
        pos_main = exists(main_element)
        if pos_main:
            all_exist = all(exists(el) for el in other_elements)
            if all_exist:
                log("check_multiple_elements: all elements found")
                return pos_main, True
        log("check_multiple_elements: not all elements found")
        return pos_main, False

    # =========================================================================
    # Assert Exists / Assert Not-Exists (raising)
    # =========================================================================

    def assert_exists(
        self,
        template: Template,
        msg: str = "",
        timeout: float = TIMEOUT,
    ) -> None:
        """Assert that the element IS visible; raise + snapshot if absent.

        Use in verification steps to confirm expected UI state.

        Raises:
            AssertionError: with a screenshot attached.
        """
        try:
            wait(template, timeout=timeout)
            log(f"assert_exists PASSED: {msg or 'element found'}")
        except TargetNotFoundError:
            snapshot(msg=f"assert_exists FAILED: {msg}")
            raise AssertionError(f"Expected element not found — {msg}")

    def assert_not_exists(
        self,
        template: Template,
        msg: str = "",
        check_delay: float = 1.0,
    ) -> None:
        """Assert that the element is NOT visible; raise + snapshot if present.

        Args:
            check_delay: How long to wait (seconds) before performing the check,
                         to let any animations finish.

        Raises:
            AssertionError: with a screenshot attached.
        """
        if check_delay > 0:
            sleep(check_delay)
        if exists(template):
            snapshot(msg=f"assert_not_exists FAILED: {msg}")
            raise AssertionError(f"Unexpected element found — {msg}")
        log(f"assert_not_exists PASSED: {msg or 'element absent as expected'}")

    def assert_visible_after_wait(
        self,
        template: Template,
        msg: str = "",
        timeout: float = TIMEOUT,
    ) -> None:
        """Alias for ``assert_exists``.

        Kept for semantic clarity in verification steps that read
        "assert visible after wait".
        """
        self.assert_exists(template, msg=msg, timeout=timeout)

    # =========================================================================
    # Text input
    # =========================================================================

    def input_text(self, text_content: str, enter: bool = False, msg: str = "") -> None:
        """Type text into the currently focused field.

        The field must already be focused (clicked) before calling this.
        Use ``clear_and_input`` to click + clear + type in one step.

        Args:
            text_content: The string to type.
            enter:        If True, send ENTER / confirm after typing.
            msg:          Label for the log entry.
        """
        text(text_content, enter=enter)
        if msg:
            log(f"Typed into {msg}: {text_content}")

    def clear_field(self, count: int = CLEAR_TEXT_KEYEVENT_COUNT) -> None:
        """Clear the currently focused text field by pressing KEYCODE_DEL.

        Args:
            count: Number of delete key events to send. Adjust for longer inputs.
        """
        for _ in range(count):
            keyevent("KEYCODE_DEL")

    def clear_and_input(
        self,
        template: Template,
        text_content: str,
        msg: str = "",
        clear_count: int = CLEAR_TEXT_KEYEVENT_COUNT,
        enter: bool = False,
    ) -> None:
        """Click a field, clear existing text, and type new content.

        Flow:
        1. wait_and_click (scrolls/waits if needed)
        2. short pause for keyboard to open
        3. send KEYCODE_DEL ×clear_count to empty the field
        4. type new text
        """
        self.wait_and_click(template, msg=msg or "input field")
        sleep(CLEAR_INPUT_PRE_TYPE_DELAY_SECONDS)
        for _ in range(clear_count):
            keyevent("KEYCODE_DEL")
        text(text_content, enter=enter)
        if msg:
            log(f"Cleared and typed into {msg}: {text_content}")

    # =========================================================================
    # Key Events
    # =========================================================================

    def press_back(self) -> None:
        """Press the Android Back hardware/soft key (KEYCODE_BACK)."""
        keyevent("KEYCODE_BACK")
        log("Pressed: BACK")

    def press_home(self) -> None:
        """Press the Android Home key (KEYCODE_HOME)."""
        keyevent("KEYCODE_HOME")
        log("Pressed: HOME")

    def press_enter(self) -> None:
        """Press the Enter / Action key (KEYCODE_ENTER)."""
        keyevent("KEYCODE_ENTER")
        log("Pressed: ENTER")

    def press_key(self, keycode: str, msg: str = "") -> None:
        """Send an arbitrary Android key event by name.

        Args:
            keycode: E.g. ``"KEYCODE_DEL"``, ``"KEYCODE_TAB"``, ``"KEYCODE_SEARCH"``.
            msg:     Optional label for the log.
        """
        keyevent(keycode)
        if msg:
            log(f"Key event {keycode}: {msg}")

    # =========================================================================
    # Snapshot / Screenshot
    # =========================================================================

    def take_snapshot(self, msg: str = "", filename: str | None = None) -> None:
        """Capture a screenshot and attach it to the Airtest report.

        Args:
            msg:      Comment displayed in the HTML report.
            filename: Optional file name for the snapshot (without path).
        """
        kwargs: dict = {"msg": msg}
        if filename:
            kwargs["filename"] = filename
        snapshot(**kwargs)
        log(f"Snapshot taken: {msg}")

    def snapshot_on_fail(self, msg: str = "") -> None:
        """Convenience: take a screenshot labelled as a failure point.

        Typically called inside ``except`` blocks to preserve evidence.
        """
        snapshot(msg=f"[FAIL] {msg}")

    # =========================================================================
    # Sleep / Timing
    # =========================================================================

    def sleep(self, seconds: float, reason: str = "") -> None:
        """Pause execution for *seconds*.

        Prefer named constants from ``settings.py`` over magic numbers.
        This wrapper logs the reason, making it traceable in reports.

        Args:
            seconds: Duration to wait.
            reason:  Why we wait (logged for traceability).
        """
        if reason:
            log(f"Sleep {seconds}s — {reason}")
        sleep(seconds)

    # =========================================================================
    # Internal helpers
    # =========================================================================

    def _require_exists(self, template: Template, msg: str = ""):
        """Wait for a template and return its position; raise if not found.

        Internal helper used by long_press and similar actions that need a
        position but should fail loudly if the element is absent.
        """
        pos = exists(template)
        if not pos:
            snapshot(msg=f"_require_exists FAILED: {msg}")
            raise Exception(f"Required element not found — {msg}")
        return pos