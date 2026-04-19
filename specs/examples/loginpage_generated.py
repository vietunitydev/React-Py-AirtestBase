# 📋 AI Auto-Generate Workflow
#
# Đây là file template được AI sinh ra từ specs/examples/login_spec.md
# Tester cần:
#   1. Chạy cap màn hình từng element trong bảng UI Elements
#   2. Thay mỗi Template("___") bằng đường dẫn ảnh thực tế
#      VD: Template("___") → Template("core/pages/images/tpl17763XXXXXX.png")
#   3. Chạy thử test: python core/tests/test_login.py
#
# Mọi Template("___") đều có comment mô tả element đó là gì.
# ---------------------------------------------------------------------------

from airtest.core.api import Template, touch, wait, sleep, exists, snapshot, log
from core.pages.basepage import BasePage

# ---------------------------------------------------------------------------
# 📸 Templates — Tester thay ảnh thực vào đây sau khi cap màn hình
# ---------------------------------------------------------------------------

# Màn hình home ban đầu khi app khởi động (dùng wait_for để chờ load)
home_view = Template("___")                   # TODO: cap màn hình home view

# Nút "Tap to Start" ở giữa màn hình splash
tabtostart_button = Template("___")           # TODO: cap nút Tap to Start

# Logo text "NEM Recall" — xác nhận đúng màn hình về
nem_recall_text = Template("___")             # TODO: cap logo text

# Nhân vật game hiển thị trên splash screen
character_game_1 = Template("___")            # TODO: cap nhân vật game

# Pop-up xác nhận tuổi (có thể không xuất hiện mọi lần)
age_panel = Template("___")                   # TODO: cap age confirmation panel

# Nút "Agree" bên trong age panel
agree_button = Template("___")                # TODO: cap nút Agree

# Nút "Continue" sau khi agree tuổi
continue_button = Template("___")             # TODO: cap nút Continue

# Nút "Guest" trên màn hình chọn phương thức đăng nhập
guest_button = Template("___")                # TODO: cap nút Guest

# Nút "Continue as Guest" trên modal xác nhận
guest_continue_confirm = Template("___")      # TODO: cap nút confirm guest

# Nút skip bài test tính cách (onboarding step 1)
skip_personal_test = Template("___")          # TODO: cap nút Skip Personal Test

# Nút skip màn hình chat onboarding (onboarding step 2)
skip_chat = Template("___")                   # TODO: cap nút Skip Chat

# Home screen sau khi đăng nhập thành công (có tutorial overlay)
home_with_tutorial = Template("___")          # TODO: cap màn hình Home + tutorial


# ---------------------------------------------------------------------------
# 🏗️ Page Object
# ---------------------------------------------------------------------------

class LoginPage(BasePage):
    """Page Object cho toàn bộ flow đăng nhập Guest.

    Được gen tự động từ: specs/examples/login_spec.md
    Xem BASEPAGE_API.md để biết chi tiết các hàm helper.
    """

    # --- Timing constants ---
    HOME_VIEW_WAIT_SECONDS = 3           # Thời gian chờ animation home
    AFTER_START_DELAY_SECONDS = 0.5      # Sau khi tap to start
    AFTER_AGE_PANEL_DELAY_SECONDS = 0.5  # Sau khi xử lý age panel
    AFTER_GUEST_CONFIRM_DELAY_SECONDS = 1  # Sau khi confirm guest
    AFTER_SKIP_PERSONAL_DELAY_SECONDS = 2  # Sau khi skip personal test
    FINAL_STABILIZE_DELAY_SECONDS = 3    # Chờ home load xong

    def __init__(self) -> None:
        super().__init__()

    # ------------------------------------------------------------------
    # Public entry point
    # ------------------------------------------------------------------

    def login(self) -> None:
        """Chạy toàn bộ guest login flow.

        Gọi hàm này từ test file để thực hiện đăng nhập.
        """
        self._wait_for_home_view()
        self._tap_to_start()
        self._handle_age_panel()
        self._login_as_guest()
        self._skip_onboarding()
        self._verify_home()

    # ------------------------------------------------------------------
    # Private step methods
    # ------------------------------------------------------------------

    def _wait_for_home_view(self) -> None:
        """Step 1-2: Chờ home view load xong và ổn định."""
        log("Step: waiting for home view")
        self.sleep(self.HOME_VIEW_WAIT_SECONDS, reason="Wait for home animation")
        self.wait_for(home_view, msg="Home view")

    def _tap_to_start(self) -> None:
        """Step 3-4: Kiểm tra elements splash và tap Tap To Start."""
        log("Step: tap to start")
        pos_start, all_exist = self.check_multiple_elements(
            tabtostart_button, nem_recall_text, character_game_1
        )
        if pos_start and all_exist:
            self.touch_pos(*pos_start, msg="Tap To Start (all elements confirmed)")
        else:
            self.snapshot_on_fail("tap_to_start: not all splash elements found")
            if pos_start:
                self.touch_pos(*pos_start, msg="Tap To Start (partial match)")
            else:
                self.wait_and_click(tabtostart_button, msg="Tap To Start button")
        self.sleep(self.AFTER_START_DELAY_SECONDS, reason="Post tap-to-start delay")

    def _handle_age_panel(self) -> None:
        """Step 5: Xử lý age confirmation panel nếu xuất hiện (optional)."""
        log("Step: handle age panel")
        if self.is_visible(age_panel):
            self.wait_and_click(agree_button, msg="Age Panel Agree")
            self.wait_and_click(continue_button, msg="Age Panel Continue")
        self.sleep(self.AFTER_AGE_PANEL_DELAY_SECONDS, reason="Post age panel delay")

    def _login_as_guest(self) -> None:
        """Step 6-8: Chọn Guest và xác nhận."""
        log("Step: login as guest")
        self.wait_and_click(guest_button, msg="Guest Login button")
        self.wait_for(guest_continue_confirm, msg="Guest continue confirm modal")
        self.wait_and_click(guest_button, msg="Guest continue confirm button")
        self.sleep(self.AFTER_GUEST_CONFIRM_DELAY_SECONDS, reason="Post guest confirm delay")

    def _skip_onboarding(self) -> None:
        """Step 9-12: Bỏ qua bài test tính cách và màn chat onboarding."""
        log("Step: skip personal test")
        self.wait_and_click(skip_personal_test, msg="Skip Personal Test")
        self.sleep(self.AFTER_SKIP_PERSONAL_DELAY_SECONDS, reason="Post skip personal delay")

        log("Step: skip chat")
        self.wait_and_click(skip_chat, msg="Skip Chat")
        self.sleep(self.FINAL_STABILIZE_DELAY_SECONDS, reason="Home stabilize")

    def _verify_home(self) -> None:
        """Step 13-14: Assert Home screen và chụp ảnh xác nhận."""
        log("Step: verify home screen")
        self.assert_exists(home_with_tutorial, msg="Home with tutorial overlay")
        self.take_snapshot(msg="Guest login successfully", filename="home_tutorial.png")
