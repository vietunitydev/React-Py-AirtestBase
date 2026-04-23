from airtest.core.api import Template, log, snapshot, exists
from core.pages.basepage import BasePage

# ---------------------------------------------------------------------------
# Templates — all image assets for Tutorial 1: Gacha flow
# ---------------------------------------------------------------------------
tut_gacha_01        = Template("___")  # TODO: cap dialog "sleeping" icon step 0
tut_gacha_02        = Template("___")  # TODO: cap dialog "excited" icon step 1
tut_gacha_03        = Template("___")  # TODO: cap dialog "waving" icon step 3
tut_gacha_04        = Template("___")  # TODO: cap dialog "excited" icon step 4
tut_gacha_05        = Template("___")  # TODO: cap dialog "happy" icon after RecallTotal view
btn_recall_toggle   = Template("___")  # TODO: cap RecallToggle button
btn_single_pull     = Template("___")  # TODO: cap SinglePullBtn
btn_confirm         = Template("___")  # TODO: cap ConfirmButton gacha confirm dialog
btn_recall_ok       = Template("___")  # TODO: cap RecallOkButton on result screen
btn_recall_home     = Template("___")  # TODO: cap RecallHomeToggle (last step, auto-advance)
overlay_continue    = Template("___")  # TODO: cap continue/overlay clickable area


class Tutorial1GachaPage(BasePage):
    """Page Object for Tutorial 1 – Gacha (Recall).

    Mirrors the 10-step (0-9) flow defined in Tutorial_1_Gacha.cs.
    Guides the user through opening Recall, pulling once,
    viewing results and returning home.
    """

    # Timing constants
    AFTER_DIALOG_DELAY_SECONDS  = 0.1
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
        self._step0_intro_sleeping()
        self._step1_intro_excited()
        self._step2_tap_recall_toggle()
        self._step3_explain_waving()
        self._step4_explain_excited()
        self._step5_tap_single_pull()
        self._step6_tap_confirm()
        self._step7_wait_recall_total()
        self._step8_tap_recall_ok()
        self._step9_tap_recall_home()

    # ------------------------------------------------------------------
    # Private step methods
    # ------------------------------------------------------------------

    def _step0_intro_sleeping(self) -> None:
        """Show sleeping icon dialog (tut_gacha_01) and tap overlay to continue."""
        log("Step: tut_gacha_01 – sleeping intro dialog")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_gacha_01, "gacha dialog step 0 (sleeping)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step1_intro_excited(self) -> None:
        """Show excited icon dialog (tut_gacha_02) and tap overlay to continue."""
        log("Step: tut_gacha_02 – excited intro dialog")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_gacha_02, "gacha dialog step 1 (excited)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step2_tap_recall_toggle(self) -> None:
        """Pointer on RecallToggle – tap to open Recall/Gacha screen."""
        log("Step: tap RecallToggle")
        self.wait_and_click(btn_recall_toggle, "RecallToggle")
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait recall screen")

    def _step3_explain_waving(self) -> None:
        """Show waving icon dialog (tut_gacha_03) – tap overlay to continue."""
        log("Step: tut_gacha_03 – waving explanation dialog")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_gacha_03, "gacha dialog step 3 (waving)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step4_explain_excited(self) -> None:
        """Show excited icon dialog (tut_gacha_04) – tap overlay to continue."""
        log("Step: tut_gacha_04 – excited explanation dialog")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_gacha_04, "gacha dialog step 4 (excited)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step5_tap_single_pull(self) -> None:
        """Pointer on SinglePullBtn – tap to perform a single gacha pull."""
        log("Step: tap SinglePullBtn")
        self.wait_and_click(btn_single_pull, "SinglePullBtn")
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait confirm dialog")

    def _step6_tap_confirm(self) -> None:
        """Pointer on ConfirmButton – confirm the gacha pull."""
        log("Step: tap ConfirmButton (gacha confirm)")
        self.wait_and_click(btn_confirm, "ConfirmButton")
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait gacha result animation")

    def _step7_wait_recall_total(self) -> None:
        """Wait for RecallTotal view to become active, then show happy dialog (tut_gacha_05)."""
        log("Step: wait for RecallTotal view + tut_gacha_05 happy dialog")
        # Poll until the result screen is visible
        from airtest.core.api import wait
        wait(tut_gacha_05, timeout=10)
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_gacha_05, "gacha result dialog (happy)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step8_tap_recall_ok(self) -> None:
        """Pointer on RecallOkButton – confirm result acknowledgement."""
        log("Step: tap RecallOkButton")
        self.wait_and_click(btn_recall_ok, "RecallOkButton")
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait home navigation")

    def _step9_tap_recall_home(self) -> None:
        """Pointer on RecallHomeToggle – return to home (last step, auto-advance)."""
        log("Step: tap RecallHomeToggle to complete Gacha tutorial")
        self.wait_and_click(btn_recall_home, "RecallHomeToggle")
        snapshot(msg="Tutorial 1 Gacha – completed")
