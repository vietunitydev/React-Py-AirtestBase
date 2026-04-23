# 📋 AUTO-GENERATED from: specs/email_login_spec.md
# Status: VERIFIED by tester
#
# ⚠️  Tester action required — thay tất cả Template("___") bằng ảnh thực:
#   1. Mở IDE tại http://localhost:3000
#   2. Điều hướng đến từng màn hình cần cap
#   3. Dùng tính năng Snapshot trong IDE → copy path
#   4. Thay Template("___") bằng Template("core/pages/images/tplXXXXXX.png")
#   5. Chạy: python core/tests/test_email_login.py
# ---------------------------------------------------------------------------

from airtest.core.api import Template, log
from core.pages.basepage import BasePage

# ---------------------------------------------------------------------------
# 📸 Templates — thay "___" bằng path ảnh thực sau khi cap màn hình
# ---------------------------------------------------------------------------

# Màn hình Splash — NEM Recall logo + nhân vật game (dùng để xác nhận app đã load)
splash_screen = Template("core/pages/images/tpl1776646421376.png")              # TODO: cap màn hình Splash (NEM Recall logo)

# Nút "Tap to Start" ở cuối màn hình splash (chữ in nghiêng, nền tối)
btn_tap_to_start = Template("core/pages/images/tpl1776646334888.png")           # TODO: cap nút "Tap to Start"

# Dialog xác nhận tuổi — tiêu đề "Age verification, Privacy Policy & Term of Service"
panel_age_verification = Template("core/pages/images/tpl1776306480780.png")     # TODO: cap toàn bộ Age Verification panel

# Checkbox "I Agree" bên trong age panel (ô vuông trống, trước khi tick)
chk_i_agree = Template("core/pages/images/tpl1776646584756.png")               # TODO: cap checkbox "I Agree" (state chưa tick)

# Nút "Continue" bên dưới checkbox trong age panel
btn_age_continue = Template("core/pages/images/tpl1776646620802.png")          # TODO: cap nút "Continue" trong age panel

# Toàn bộ dialog Login (dùng để xác nhận dialog đang hiển thị)
dialog_login = Template("core/pages/images/tpl1776647473221.png")              # TODO: cap Login dialog (full dialog)

# Ô nhập email — placeholder "ex: NEM@example.com", có icon email bên trái
field_email = Template("core/pages/images/tpl1776646670479.png")               # TODO: cap field email (trạng thái empty)

# Ô nhập mật khẩu — placeholder "Please enter 8-16 characters", có icon eye bên phải
field_password = Template("core/pages/images/tpl1776646692962.png")            # TODO: cap field password (trạng thái empty)

# Nút "Login" màu xanh dương, full-width bên dưới 2 fields
btn_login = Template("core/pages/images/tpl1776646713114.png")                 # TODO: cap nút "Login" (màu xanh)

# Màn hình chính sau khi đăng nhập thành công (Home screen)
home_screen = Template("core/pages/images/tpl1776647896298.png")              # TODO: cap Home screen (sau login thành công)

# Thông báo lỗi khi sai email/mật khẩu (toast message hoặc text đỏ)
lbl_login_error = Template("core/pages/images/tpl1776646771124.png")          # TODO: cap error toast/label khi login thất bại


# ---------------------------------------------------------------------------
# 🏗️ Page Object
# ---------------------------------------------------------------------------

class EmailLoginPage(BasePage):
    """Page Object cho flow đăng nhập bằng Email + Mật khẩu.

    Gen từ: specs/email_login_spec.md (VERIFIED)
    Tham khảo API: specs/BASEPAGE_API.md

    Flow:
        Splash → Tap to Start → Age Panel → Login Dialog
        → Nhập email/password → Login → Home Screen
    """

    # --- Timing constants ---
    SPLASH_STABILIZE_SECONDS = 2           # Chờ animation splash ổn định
    CHECKBOX_ANIMATION_SECONDS = 0.5       # Chờ animation sau khi tick I Agree
    HOME_LOAD_SECONDS = 3                  # Chờ Home screen load sau khi đăng nhập

    def __init__(self) -> None:
        super().__init__()

    # ------------------------------------------------------------------
    # Public entry points
    # ------------------------------------------------------------------

    def login(self, email: str, password: str) -> None:
        """Thực hiện toàn bộ flow đăng nhập bằng email + mật khẩu.

        Args:
            email:    Địa chỉ email tài khoản.
            password: Mật khẩu tài khoản.

        Raises:
            AssertionError: Nếu Home screen không xuất hiện sau khi đăng nhập.
            Exception:      Nếu bất kỳ element nào không được tìm thấy trong timeout.
        """
        self._wait_for_splash()
        self._tap_to_start()
        self._handle_age_panel()
        self._fill_and_submit(email, password)
        self._verify_home()

    # ------------------------------------------------------------------
    # Private step methods
    # ------------------------------------------------------------------

    def _wait_for_splash(self) -> None:
        """Step 1-2: Chờ màn hình Splash load và animation ổn định."""
        log("Step: wait for splash screen")
        self.sleep(self.SPLASH_STABILIZE_SECONDS, reason="Splash animation stabilize")
        self.wait_for(splash_screen, msg="Splash screen (NEM Recall)")

    def _tap_to_start(self) -> None:
        """Step 3: Tap nút 'Tap to Start' để bắt đầu flow."""
        log("Step: tap to start")
        self.wait_and_click(btn_tap_to_start, msg="Tap to Start button")

    def _handle_age_panel(self) -> None:
        """Step 4-7: Xử lý Age Verification panel nếu xuất hiện (optional).

        Flow trong panel:
            1. Tick checkbox "I Agree"
            2. Tap "Continue"

        Nếu panel không xuất hiện → bỏ qua, Login dialog xuất hiện trực tiếp.
        """
        log("Step: handle age verification panel")
        if self.is_visible(panel_age_verification):
            log("Age panel detected — proceeding with agreement")
            self.assert_exists(panel_age_verification, msg="Age verification panel")
            self.wait_and_click(chk_i_agree, msg="I Agree checkbox")
            self.sleep(self.CHECKBOX_ANIMATION_SECONDS, reason="Checkbox tick animation")
            self.wait_and_click(btn_age_continue, msg="Age Continue button")
        else:
            log("Age panel not present — skipping")

    def _fill_and_submit(self, email: str, password: str) -> None:
        """Step 8-11: Xác nhận Login dialog, nhập thông tin và submit.

        Args:
            email:    Email cần nhập vào field.
            password: Mật khẩu cần nhập vào field.
        """
        log("Step: fill login form and submit")
        self.assert_exists(dialog_login, msg="Login dialog visible")
        self.clear_and_input(field_email, email, msg="Email field", enter=False)
        self.clear_and_input(field_password, password, msg="Password field", enter=False)
        self.wait_and_click(btn_login, msg="Login button")
        self.sleep(self.HOME_LOAD_SECONDS, reason="Home screen loading after login")

    def _verify_home(self) -> None:
        """Step 12-14: Assert Home screen xuất hiện và chụp ảnh xác nhận."""
        log("Step: verify home screen after login")
        self.assert_exists(home_screen, msg="Home screen after email login")
        self.take_snapshot(msg="Email login successfully", filename="home_after_login.png")
