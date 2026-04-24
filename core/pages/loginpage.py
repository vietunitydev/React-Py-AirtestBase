from airtest.core.api import Template, touch, wait, sleep, exists, snapshot, log
from core.pages.basepage import BasePage

# ---------------------------------------------------------------------------
# Templates — all image assets for Login flow
# ---------------------------------------------------------------------------
app_icon = Template(r"core/pages/images/tpl1776328961459.png")
home_view = Template(r"core/pages/images/tpl1776329195087.png")

tabtostart_button = Template(r"core/pages/images/tpl1776306132157.png")
nem_recall_text = Template(r"core/pages/images/tpl1776306162061.png")
character_game_1 = Template(r"core/pages/images/tpl1776306174455.png")

download_asset = Template("core/pages/images/tpl1776918044491.png")  # TODO: cap màn hình download asset (progress bar / loading screen)

age_panel = Template(r"core/pages/images/tpl1776306480780.png")
agree_button = Template(r"core/pages/images/tpl1776306640291.png", target_pos=4)
continue_button = Template(r"core/pages/images/tpl1776306734574.png")

guest_button = Template(r"core/pages/images/tpl1776306776247.png")
guest_continue_confirm = Template(r"core/pages/images/tpl1776306995245.png")

skip_personal_test = Template(r"core/pages/images/tpl1776307209555.png")
skip_chat = Template(r"core/pages/images/tpl1776307159710.png")
home_with_tutorial = Template(r"core/pages/images/tpl1776307760992.png")

# Templates for settings/logout (spare — for future use in other pages)
setting_button = Template(r"core/pages/images/tpl1776305454423.png")
account_button = Template(r"core/pages/images/tpl1776305682167.png")
logout_button = Template(r"core/pages/images/tpl1776305835660.png")
email_button = Template(r"core/pages/images/tpl1776305870570.png")
google_button = Template(r"core/pages/images/tpl1776305879732.png")
confirm_panel = Template(r"core/pages/images/tpl1776305987762.png")
logout_button_panel_confirm = Template(r"core/pages/images/tpl1776308127367.png")


class LoginPage(BasePage):
    """Page Object for the entire login / onboarding flow."""

    # Timing constants — defined per screen
    HOME_VIEW_WAIT_SECONDS = 6
    AFTER_START_DELAY_SECONDS = 0.5
    AFTER_AGE_PANEL_DELAY_SECONDS = 0.5
    AFTER_GUEST_CONFIRM_DELAY_SECONDS = 1
    AFTER_SKIP_PERSONAL_DELAY_SECONDS = 2
    FINAL_STABILIZE_DELAY_SECONDS = 3
    DOWNLOAD_ASSET_EXTRA_WAIT_SECONDS = 20

    def __init__(self) -> None:
        super().__init__()

    # ------------------------------------------------------------------
    # Public entry point
    # ------------------------------------------------------------------

    def login(self) -> None:
        """Execute the full guest login flow."""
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
        """Wait for the home screen to finish loading."""
        log("Step: waiting for home view")
        sleep(self.HOME_VIEW_WAIT_SECONDS)
        wait(home_view)

    def _tap_to_start(self) -> None:
        """Click the Tap To Start button.

        Nếu sau khi tap xuất hiện màn hình download asset (progress bar loading),
        chờ thêm DOWNLOAD_ASSET_EXTRA_WAIT_SECONDS trước khi tiếp tục.
        """
                # Nếu màn hình download asset xuất hiện, đợi thêm để download xong
        if exists(download_asset):
            log("Step: download asset detected – waiting extra time")
            snapshot(msg="download_asset_detected")
            sleep(self.DOWNLOAD_ASSET_EXTRA_WAIT_SECONDS)

        log("Step: tap to start")
        sleep(self.AFTER_START_DELAY_SECONDS)
        pos_start, all_exist = self.check_multiple_elements(
            tabtostart_button, nem_recall_text, character_game_1
        )
        sleep(2)
        if pos_start and all_exist:
            touch(nem_recall_text)
        else:
            snapshot(msg="tap_to_start: not all elements found, retrying")
            if pos_start:
                touch(nem_recall_text)
            else:
                self.wait_and_click(nem_recall_text, "Tab To Start button")

        sleep(self.AFTER_START_DELAY_SECONDS)

    def _handle_age_panel(self) -> None:
        """Handle age confirmation panel if it appears."""
        log("Step: handle age panel")
        wait(age_panel, 20)
        touch(agree_button)
        sleep(0.5)
        touch(continue_button)
        sleep(self.AFTER_AGE_PANEL_DELAY_SECONDS)

    def _login_as_guest(self) -> None:
        """Select Guest login and confirm."""
        log("Step: login as guest")
        touch(guest_button)
        wait(guest_continue_confirm)
        touch(guest_button)
        sleep(self.AFTER_GUEST_CONFIRM_DELAY_SECONDS)

    def _skip_onboarding(self) -> None:
        """Skip personal test và skip chat."""
        log("Step: skip personal test")
        sleep(6)
        wait(skip_personal_test,10)
        touch(skip_personal_test)
        sleep(self.AFTER_SKIP_PERSONAL_DELAY_SECONDS)

        log("Step: skip chat")
        sleep(5)
        wait(skip_chat,10)
        touch(skip_chat)
        sleep(self.FINAL_STABILIZE_DELAY_SECONDS)

    def _verify_home(self) -> None:
        """Chụp screenshot xác nhận đã vào Home."""
        log("Step: verify home screen")
        if exists(home_with_tutorial):
            snapshot(msg="Guest login successfully", filename="home_tutorial.png")
