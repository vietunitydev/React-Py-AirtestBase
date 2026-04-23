from airtest.core.api import Template, log, snapshot, exists
from core.pages.basepage import BasePage

# ---------------------------------------------------------------------------
# Templates — all image assets for Tutorial 6: Server Dive flow
# ---------------------------------------------------------------------------
tut_server_00     = Template("___")  # TODO: cap dialog "pointing" beside ChapterItemNEM Chapter 1
tut_server_01     = Template("___")  # TODO: cap dialog "pointing" beside StartButtonTeam
btn_nem_story     = Template("___")  # TODO: cap NemStoryToggle
btn_back_nem_eps  = Template("___")  # TODO: cap BackButtonNEMEpisodesPanel
btn_chapter_nem   = Template("___")  # TODO: cap ChapterItemNEM Chapter 1
btn_episode_nem   = Template("___")  # TODO: cap EpisodeNEMItem (auto-advance on click)
btn_start_team    = Template("___")  # TODO: cap StartButtonTeam


class Tutorial6ServerDivePage(BasePage):
    """Page Object for Tutorial 6 – Server Dive (NEM Episodes).

    Mirrors the 3-step (0-2) flow in Tutorial_6_ServerDive.cs.
    Guides the player to the NEM server story chapter,
    selects an episode, then starts with the team.
    """

    # Timing constants
    AFTER_DIALOG_DELAY_SECONDS  = 0.1
    AFTER_STEP_PAUSE_SECONDS    = 0.5
    WAIT_TARGET_SECONDS         = 3

    def __init__(self) -> None:
        super().__init__()

    # ------------------------------------------------------------------
    # Public entry point
    # ------------------------------------------------------------------

    def run_flow(self) -> None:
        """Execute the full Server Dive tutorial flow (steps 0-2)."""
        self._step0_navigate_and_point_chapter()
        self._step1_tap_episode_nem()
        self._step2_explain_start_button()

    # ------------------------------------------------------------------
    # Private step methods
    # ------------------------------------------------------------------

    def _step0_navigate_and_point_chapter(self) -> None:
        """Navigate NEM story → back if needed → locked pointer on ChapterItemNEM Chapter 1."""
        log("Step: tut_server_00 – navigate NEM + point ChapterItemNEM Chapter 1")
        # Invoke NemStoryToggle (auto)
        self.wait_and_click(btn_nem_story, "NemStoryToggle")
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait NEM panel")
        # Back if NEMEpisodesPanel appeared
        if exists(btn_back_nem_eps):
            self.wait_and_click(btn_back_nem_eps, "BackButtonNEMEpisodesPanel")
            self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait chapter list")
        # If ChapterItemNEM Chapter 1 exists, show dialog and tap; else skip
        if exists(btn_chapter_nem):
            self.wait_and_click(btn_chapter_nem, "ChapterItemNEM Chapter 1")
            self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait episode list")
            self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
            self.wait_and_click(tut_server_00, "server dialog step 0 – chapter pointer")
            self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait pointer unlock")
        else:
            log("Step: ChapterItemNEM Chapter 1 not found – skipping to step 1")

    def _step1_tap_episode_nem(self) -> None:
        """Pointer on EpisodeNEMItem – tap (auto-advance, last non-trivial step)."""
        log("Step: tap EpisodeNEMItem")
        if exists(btn_episode_nem):
            self.wait_and_click(btn_episode_nem, "EpisodeNEMItem")
            self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait team selection")
        else:
            log("Step: EpisodeNEMItem not found – skipping")

    def _step2_explain_start_button(self) -> None:
        """Locked pointer on StartButtonTeam + dialog (tut_server_01)."""
        log("Step: tut_server_01 – explain StartButtonTeam")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_server_01, "server dialog step 2 – start button")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait pointer unlock")
        snapshot(msg="Tutorial 6 ServerDive – completed")
