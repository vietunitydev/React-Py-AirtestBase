# BasePage API Reference

> File: `core/pages/basepage.py`  
> All Page Objects must inherit from `BasePage` and call `super().__init__()`.

---

## 📦 Import

```python
from core.pages.basepage import BasePage
from airtest.core.api import Template
```

---

## 🔧 Constructor

| Method | Description |
|--------|-------------|
| `__init__()` | Sets `ST.THRESHOLD = DEFAULT_THRESHOLD` (from settings). Always call `super().__init__()` in child classes. |

---

## 👆 Touch / Tap

| Method | Signature | Description |
|--------|-----------|-------------|
| `touch_template` | `(template, msg="")` | Tap a template immediately (no wait). Use when element is guaranteed visible. |
| `touch_pos` | `(x, y, msg="")` | Tap at absolute pixel coordinate `(x, y)`. |
| `double_touch` | `(template, msg="")` | Double-tap a template (two taps with 0.1s gap). |
| `long_press` | `(template, duration=2.0, msg="")` | Long-press a template for `duration` seconds. |
| `wait_and_click` | `(template, timeout=TIMEOUT, msg="")` | **Most common.** Wait for element, then tap. Takes failure snapshot if not found. |

---

## ⏳ Wait

| Method | Signature | Description |
|--------|-----------|-------------|
| `wait_for` | `(template, timeout=TIMEOUT, msg="")` | Wait until template appears; returns position. Raises + snapshots on timeout. |
| `wait_and_click` | `(template, timeout=TIMEOUT, msg="")` | Wait + tap in one step (see Touch section). |

---

## 👆 Swipe / Scroll

| Method | Signature | Description |
|--------|-----------|-------------|
| `swipe_up` | `(distance=500, duration=0.5)` | Scroll content upward. |
| `swipe_down` | `(distance=500, duration=0.5)` | Scroll content downward. |
| `swipe_left` | `(distance=400, duration=0.5)` | Swipe left (next slide / carousel). |
| `swipe_right` | `(distance=400, duration=0.5)` | Swipe right (previous slide / open drawer). |
| `swipe_from_to` | `(start: tuple, end: tuple, duration=0.5, msg="")` | Generic swipe between two (x,y) points. |

---

## 👁️ Exists / Visibility (non-raising)

| Method | Signature | Description |
|--------|-----------|-------------|
| `is_visible` | `(template)` | Returns `True` / `False`. Never raises. Soft check. |
| `get_position` | `(template)` | Returns `(x, y)` or `False`. Wraps `airtest.exists()`. |
| `check_multiple_elements` | `(main_element, *other_elements)` | Returns `(pos_main, all_exist_bool)`. Checks main + all extras. |

---

## ✅ Assert Exists / Assert Not-Exists (raising)

These functions are used in **verification steps**. They fail loudly with a snapshot.

| Method | Signature | Description |
|--------|-----------|-------------|
| `assert_exists` | `(template, msg="", timeout=TIMEOUT)` | Asserts element **IS** visible. Raises `AssertionError` + snapshot if absent. |
| `assert_not_exists` | `(template, msg="", check_delay=1.0)` | Asserts element **IS NOT** visible. Raises `AssertionError` + snapshot if present. |
| `assert_visible_after_wait` | `(template, msg="", timeout=TIMEOUT)` | Alias for `assert_exists`. Semantic for post-action verification. |

---

## ⌨️ Text Input

| Method | Signature | Description |
|--------|-----------|-------------|
| `input_text` | `(text_content, enter=False, msg="")` | Type into already-focused field. |
| `clear_field` | `(count=CLEAR_TEXT_KEYEVENT_COUNT)` | Clear focused field by sending `KEYCODE_DEL` × count. |
| `clear_and_input` | `(template, text_content, msg="", clear_count=15, enter=False)` | **Most common.** Wait+click field → clear → type. |

---

## 🔑 Key Events

| Method | Signature | Description |
|--------|-----------|-------------|
| `press_back` | `()` | Android Back key (`KEYCODE_BACK`). |
| `press_home` | `()` | Android Home key (`KEYCODE_HOME`). |
| `press_enter` | `()` | Enter / Action key (`KEYCODE_ENTER`). |
| `press_key` | `(keycode, msg="")` | Send any arbitrary key event by name. |

---

## 📸 Snapshot

| Method | Signature | Description |
|--------|-----------|-------------|
| `take_snapshot` | `(msg="", filename=None)` | Capture screenshot; attach to Airtest HTML report. |
| `snapshot_on_fail` | `(msg="")` | Convenience wrapper — labels snapshot as `[FAIL]`. Call inside `except` blocks. |

---

## 💤 Sleep

| Method | Signature | Description |
|--------|-----------|-------------|
| `self.sleep` | `(seconds, reason="")` | Pause for `seconds`. Logs reason for traceability. |

---

## ⚙️ Internal Helpers

| Method | Description |
|--------|-------------|
| `_require_exists(template, msg="")` | Wait + return position; raise if not found. Used internally by `long_press` etc. |

---

## 📋 Constants (from `settings.py`)

| Constant | Default | Description |
|----------|---------|-------------|
| `DEFAULT_THRESHOLD` | `0.8` | Image-matching confidence threshold. |
| `TIMEOUT` | `20` | Default wait timeout in seconds. |
| `CLEAR_TEXT_KEYEVENT_COUNT` | `15` | Delete presses when clearing a text field. |
| `CLEAR_INPUT_PRE_TYPE_DELAY_SECONDS` | `0.5` | Delay after clicking field before clearing. |

---

## 💡 Usage Pattern

```python
# In a Page Object:
class MyPage(BasePage):
    def __init__(self):
        super().__init__()

    def do_something(self):
        # 1. Wait + click
        self.wait_and_click(BTN_SUBMIT, msg="Submit Button")

        # 2. Assert result visible
        self.assert_exists(LBL_SUCCESS, msg="Success Label")

        # 3. Snapshot evidence
        self.take_snapshot(msg="Action completed", filename="success.png")
```
