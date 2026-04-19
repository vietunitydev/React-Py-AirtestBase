# Copilot Instructions — AirtestBase Project

## Project Overview
This is a **mobile app test automation framework** built with:
- **Airtest** (image-matching automation for Android)
- **Python** + **Page Object Model (POM)**
- Custom **BasePage** providing all helper methods

## Architecture
```
core/
├── pages/          → Page Object classes (inherit BasePage)
│   ├── basepage.py → Base class with ALL helper methods
│   └── loginpage.py
├── tests/          → Test runner scripts
│   └── test_login.py
└── configs/
    └── settings.py → All constants and config

specs/
├── BASEPAGE_API.md         → Full API reference for BasePage
├── OPEN_SPEC_TEMPLATE.md   → Template for AI spec generation
├── WORKFLOW.md             → End-to-end automation workflow
└── examples/               → Reference implementations
```

## Key Rules (always follow)

1. **Page Objects MUST inherit BasePage** and call `super().__init__()`
2. **Use BasePage methods only** — never call `touch()`, `wait()`, `sleep()`, `exists()`, `snapshot()` directly in page objects
3. **Images use Template("___")** as placeholder — tester replaces with real paths
4. **Every Template("___") needs a comment** describing the element
5. **Timing: use named constants** at class level (e.g. `AFTER_LOGIN_DELAY_SECONDS = 2`), not magic numbers
6. **Logging: use `log()`** at the start of each step method

## Custom Skills (Slash Commands)
- `/generate-flow-test` — Generate spec flow markdown from feature description + design images
- `/generate-code-test` — Generate page object + test file from a verified spec

## BasePage API Quick Reference
See [specs/BASEPAGE_API.md](../specs/BASEPAGE_API.md) for the full list.

Most used methods:
- `wait_and_click(template, msg="")` — wait + tap
- `assert_exists(template, msg="")` — verify element present
- `assert_not_exists(template, msg="")` — verify element absent
- `clear_and_input(template, text, msg="")` — tap + clear + type
- `take_snapshot(msg="", filename=None)` — screenshot to report
- `self.sleep(seconds, reason="")` — wait with log
- `is_visible(template)` → bool — soft check
- `swipe_up/down/left/right()` — scroll actions
- `press_back()`, `press_home()` — hardware keys
