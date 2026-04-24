from airtest.core.api import Template, touch, wait, log, snapshot, exists
from core.pages.basepage import BasePage

# ---------------------------------------------------------------------------
# Templates — all image assets for Tutorial 1: Gacha flow
# ---------------------------------------------------------------------------
tut_gacha_01        = Template("core/pages/images/tut1_text1.png")  # TODO: cap dialog "sleeping" icon step 0
tut_gacha_01_btn        = Template("core/pages/images/tap_to_continue_btn.png")  # TODO: cap dialog "sleeping" icon step 0
tut_gacha_02        = Template("core/pages/images/tut1_text2.png")  # TODO: cap dialog "excited" icon step 1
tut_gacha_02_btn        = Template("core/pages/images/tap_to_continue_btn.png")  # TODO: cap dialog "sleeping" icon step 0
tut_gacha_03        = Template("core/pages/images/tut1_text3.png")  # TODO: cap dialog "waving" icon step 3
tut_gacha_03_btn        = Template("core/pages/images/tap_to_continue_btn.png")
tut_gacha_04        = Template("core/pages/images/tut1_text4.png")  # TODO: cap dialog "excited" icon step 4
tut_gacha_04_btn        = Template("core/pages/images/tap_to_continue_btn.png")
tut_gacha_05        = Template("core/pages/images/tut1_text5.png")  # TODO: cap dialog "happy" icon after RecallTotal view
tut_gacha_05_btn        = Template("core/pages/images/tap_to_continue_btn.png")
btn_recall_toggle   = Template("core/pages/images/recall_btn.png")  # TODO: cap RecallToggle button
btn_single_pull     = Template("core/pages/images/tut1_singlepull.png")  # TODO: cap SinglePullBtn
btn_confirm         = Template("core/pages/images/tut1_confirm.png")  # TODO: cap ConfirmButton gacha confirm dialog
btn_recall_ok       = Template("core/pages/images/tut1_ok.png")  # TODO: cap RecallOkButton on result screen
btn_recall_home     = Template("core/pages/images/tut1_home.png")  # TODO: cap RecallHomeToggle (last step, auto-advance)
overlay_continue    = Template("core/pages/images/tap_to_continue_btn.png")  # TODO: cap continue/overlay clickable area
btn_skip    = Template("core/pages/images/tut1_skip.png")  # TODO: cap continue/overlay clickable area

tabtostart_button = Template(r"core/pages/images/tpl1776306132157.png")
nem_recall_text = Template(r"core/pages/images/tpl1776306162061.png")
character_game_1 = Template(r"core/pages/images/tpl1776306174455.png")

class Tutorial1GachaPage(BasePage):
    """Page Object for Tutorial 1 – Gacha (Recall).

    Mirrors the 10-step (0-9) flow defined in Tutorial_1_Gacha.cs.
    Guides the user through opening Recall, pulling once,
    viewing results and returning home.
    """

    # Timing constants
    AFTER_DIALOG_DELAY_SECONDS  = 3
    WAIT_VIEW_POLL_SECONDS      = 0.5
    WAIT_TARGET_SECONDS         = 3
    AFTER_STEP_PAUSE_SECONDS    = 0.5

    def __init__(self) -> None:
        super().__init__()

    # ------------------------------------------------------------------
    # Public entry point
    # ------------------------------------------------------------------

    def run_flow(self) -> None:
        """Execute the full Gacha tutorial flow (steps 0-9)."""
        self._tap_to_start()
        self._step0_intro_sleeping()
        self._step1_intro_excited()
        self._step2_tap_recall_toggle()
        self._step3_explain_waving()
        self._step4_explain_excited()
        self._step5_tap_single_pull()
        self._step6_tap_confirm()
        self._step6_tap_skip()
        self._step7_wait_recall_total()
        self._step8_tap_recall_ok()
        self._step9_tap_recall_home()

    # ------------------------------------------------------------------
    # Private step methods
    # ------------------------------------------------------------------

    def _step0_intro_sleeping(self) -> None:
        """Show sleeping icon dialog (tut_gacha_01) and tap overlay to continue."""
        log("Step: tut_gacha_01 – sleeping intro dialog")
        self.sleep(3, reason="wait dialog to show")
        wait(tut_gacha_01, timeout=20)
        touch(tut_gacha_01_btn)
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step1_intro_excited(self) -> None:
        """Show excited icon dialog (tut_gacha_02) and tap overlay to continue."""
        log("Step: tut_gacha_02 – excited intro dialog")
        self.sleep(3, reason="wait dialog to show")
        wait(tut_gacha_02, timeout=20)
        touch(tut_gacha_02_btn)
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step2_tap_recall_toggle(self) -> None:
        """Pointer on RecallToggle – tap to open Recall/Gacha screen."""
        log("Step: tap RecallToggle")
        self.sleep(3, reason="wait recall button to show")
        wait(btn_recall_toggle, timeout=20)
        touch(btn_recall_toggle)
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait recall screen")

    def _step3_explain_waving(self) -> None:
        """Show waving icon dialog (tut_gacha_03) – tap overlay to continue."""
        log("Step: tut_gacha_03 – waving explanation dialog")
        self.sleep(3, reason="wait dialog to show")
        wait(tut_gacha_03, timeout=20)
        touch(tut_gacha_03_btn)
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step4_explain_excited(self) -> None:
        """Show excited icon dialog (tut_gacha_04) – tap overlay to continue."""
        log("Step: tut_gacha_04 – excited explanation dialog")
        self.sleep(3, reason="wait dialog to show")
        wait(tut_gacha_04, timeout=20)
        touch(tut_gacha_04_btn)
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step5_tap_single_pull(self) -> None:
        """Pointer on SinglePullBtn – tap to perform a single gacha pull."""
        log("Step: tap SinglePullBtn")
        self.sleep(3, reason="wait single pull button to show")
        wait(btn_single_pull, timeout=20)
        touch(btn_single_pull)
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait confirm dialog")

    def _step6_tap_confirm(self) -> None:
        """Pointer on ConfirmButton – confirm the gacha pull."""
        log("Step: tap ConfirmButton (gacha confirm)")
        self.sleep(2, reason="wait confirm button to show")
        wait(btn_confirm, timeout=20)
        touch(btn_confirm)
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait gacha result animation")

    def _step6_tap_skip(self) -> None:
        """Pointer on SkipButton – skip the gacha pull."""
        log("Step: tap SkipButton (gacha skip)")
        self.sleep(2, reason="wait skip button to show")
        pos = wait(btn_skip, timeout=20)
        touch(pos)
        self.sleep(2, reason="wait skip button to show")
        touch(pos)
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait gacha result animation")

    def _step7_wait_recall_total(self) -> None:
        """Wait for RecallTotal view to become active, then show happy dialog (tut_gacha_05)."""
        log("Step: wait for RecallTotal view + tut_gacha_05 happy dialog")
        # Poll until the result screen is visible
        self.sleep(3, reason="wait gacha result animation")
        # tap to continue 
        wait(tut_gacha_05, timeout=20)
        touch(tut_gacha_05_btn)
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step8_tap_recall_ok(self) -> None:
        """Pointer on RecallOkButton – wait recall ok acknowledgement."""
        log("Step: tap RecallOkButton")
        self.sleep(1, reason="wait recall ok to show")
        wait(btn_recall_ok, timeout=20)
        touch(btn_recall_ok)
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait home navigation")

    def _step9_tap_recall_home(self) -> None:
        """Pointer on RecallHomeToggle – return to home (last step, auto-advance)."""
        log("Step: tap RecallHomeToggle to complete Gacha tutorial")
        self.sleep(2, reason="wait recall ok to show")
        wait(btn_recall_home, timeout=10)
        touch(btn_recall_home)
        snapshot(msg="Tutorial 1 Gacha – completed")

    def _tap_to_start(self) -> None:
        """Click the Tap To Start button."""
        log("Step: tap to start")
        self.sleep(5)
        pos_start, all_exist = self.check_multiple_elements(
            tabtostart_button, nem_recall_text, character_game_1
        )
        if pos_start and all_exist:
            touch(pos_start)
        else:
            snapshot(msg="tap_to_start: not all elements found, retrying")
            if pos_start:
                touch(pos_start)
            else:
                wait(tabtostart_button, timeout=20)
                touch(tabtostart_button)
        self.sleep(3)