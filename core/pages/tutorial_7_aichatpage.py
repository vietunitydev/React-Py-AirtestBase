from airtest.core.api import Template, log, snapshot
from core.pages.basepage import BasePage

# ---------------------------------------------------------------------------
# Templates — all image assets for Tutorial 7: AI Chat flow
# ---------------------------------------------------------------------------
tut_ai_00         = Template("___")  # TODO: cap dialog "pointing" step 0 AI intro
tut_ai_01         = Template("___")  # TODO: cap dialog "pointing" step 1 AI explanation
btn_link_avatar   = Template("___")  # TODO: cap LinkAvatarItem (last step, auto-advance)
overlay_continue  = Template("___")  # TODO: cap continue/overlay area


class Tutorial7AIChatPage(BasePage):
    """Page Object for Tutorial 7 – AI Chat.

    Mirrors the 3-step (0-2) flow in Tutorial_7_AIChat.cs.
    Introduces the AI chat feature and guides the player
    to link their avatar.
    """

    # Timing constants
    AFTER_DIALOG_DELAY_SECONDS  = 0.3
    AFTER_STEP_PAUSE_SECONDS    = 0.5

    def __init__(self) -> None:
        super().__init__()

    # ------------------------------------------------------------------
    # Public entry point
    # ------------------------------------------------------------------

    def run_flow(self) -> None:
        """Execute the full AI Chat tutorial flow (steps 0-2)."""
        self._step0_intro_ai()
        self._step1_explain_ai()
        self._step2_tap_link_avatar()

    # ------------------------------------------------------------------
    # Private step methods
    # ------------------------------------------------------------------

    def _step0_intro_ai(self) -> None:
        """Show pointing icon dialog (tut_ai_00) – tap overlay to continue."""
        log("Step: tut_ai_00 – AI Chat intro dialog (pointing)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_ai_00, "AI chat dialog step 0 (pointing)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step1_explain_ai(self) -> None:
        """Show pointing icon dialog (tut_ai_01) – tap overlay to continue."""
        log("Step: tut_ai_01 – AI Chat explanation dialog (pointing)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_ai_01, "AI chat dialog step 1 (pointing)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step2_tap_link_avatar(self) -> None:
        """Pointer on LinkAvatarItem – tap to link avatar (last step, auto-advance)."""
        log("Step: tap LinkAvatarItem to complete AI Chat tutorial")
        self.wait_and_click(btn_link_avatar, "LinkAvatarItem")
        snapshot(msg="Tutorial 7 AIChat – completed")
