from airtest.core.api import Template, log, snapshot, exists
from core.pages.basepage import BasePage

# ---------------------------------------------------------------------------
# Templates — all image assets for Tutorial 5: Trial Tower flow
# ---------------------------------------------------------------------------
tut_tower_00        = Template("___")  # TODO: cap dialog "waving" step 0
tut_tower_01        = Template("___")  # TODO: cap dialog "pointing" beside ChapterItemTrialNEM
tut_tower_02        = Template("___")  # TODO: cap dialog "panicked" beside TowerGroupItem
tut_tower_03        = Template("___")  # TODO: cap dialog "waving" step 3
tut_tower_04        = Template("___")  # TODO: cap dialog "panicked" beside EpisodeRow 1
tut_tower_05        = Template("___")  # TODO: cap dialog "happy" beside TowerStartButton
btn_nem_story       = Template("___")  # TODO: cap NemStoryToggle button
btn_back_nem_eps    = Template("___")  # TODO: cap BackButtonNEMEpisodesPanel
btn_chapter_trial   = Template("___")  # TODO: cap ChapterItemTrialNEM Chapter 1
btn_tower_group     = Template("___")  # TODO: cap TowerGroupItem
btn_episode_row_1   = Template("___")  # TODO: cap EpisodeRow 1
btn_tower_start     = Template("___")  # TODO: cap TowerStartButton
overlay_continue    = Template("___")  # TODO: cap overlay/continue area


class Tutorial5TrialTowerPage(BasePage):
    """Page Object for Tutorial 5 – Trial Tower.

    Mirrors the 6-step (0-5) flow in Tutorial_5_TrialTower.cs.
    Introduces the NEM Trial Tower to the player and guides them
    to select a chapter group and start a tower episode.
    """

    # Timing constants
    AFTER_DIALOG_DELAY_SECONDS  = 0.1
    AFTER_STEP_PAUSE_SECONDS    = 0.5
    WAIT_VIEW_POLL_SECONDS      = 0.1
    WAIT_TARGET_SECONDS         = 3

    def __init__(self) -> None:
        super().__init__()

    # ------------------------------------------------------------------
    # Public entry point
    # ------------------------------------------------------------------

    def run_flow(self) -> None:
        """Execute the full Trial Tower tutorial flow (steps 0-5)."""
        self._step0_intro_navigate_nem()
        self._step1_point_trial_chapter()
        self._step2_wait_tower_tap_group()
        self._step3_dialog_waving()
        self._step4_wait_tower_episodes_tap_row()
        self._step5_explain_start_button()

    # ------------------------------------------------------------------
    # Private step methods
    # ------------------------------------------------------------------

    def _step0_intro_navigate_nem(self) -> None:
        """Dialog (tut_tower_00) then auto-navigate: tap NemStoryToggle → back if needed."""
        log("Step: tut_tower_00 – waving intro + navigate NEM story")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_tower_00, "tower dialog step 0 (waving)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait after dialog")
        # Invoke NemStoryToggle
        self.wait_and_click(btn_nem_story, "NemStoryToggle")
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait NEM episodes panel")
        # Click Back if NEMEpisodesPanel appeared
        if exists(btn_back_nem_eps):
            self.wait_and_click(btn_back_nem_eps, "BackButtonNEMEpisodesPanel")
            self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait chapter list")

    def _step1_point_trial_chapter(self) -> None:
        """Locked pointer on ChapterItemTrialNEM Chapter 1 + dialog (tut_tower_01)."""
        log("Step: tut_tower_01 – explain ChapterItemTrialNEM Chapter 1")
        self.wait_and_click(btn_chapter_trial, "ChapterItemTrialNEM Chapter 1")
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait Tower view")

    def _step2_wait_tower_tap_group(self) -> None:
        """Wait for Tower view, then locked pointer on TowerGroupItem + dialog (tut_tower_02)."""
        log("Step: tut_tower_02 – explain TowerGroupItem")
        self.wait_and_click(btn_tower_group, "TowerGroupItem")
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait TowerEpisodes view")

    def _step3_dialog_waving(self) -> None:
        """Waving dialog (tut_tower_03) – tap overlay to continue."""
        log("Step: tut_tower_03 – waving encouragement dialog")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_tower_03, "tower dialog step 3 (waving)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step4_wait_tower_episodes_tap_row(self) -> None:
        """Wait for TowerEpisodes view, locked pointer on EpisodeRow 1 + dialog (tut_tower_04)."""
        log("Step: tut_tower_04 – explain EpisodeRow 1")
        self.wait_and_click(btn_episode_row_1, "EpisodeRow 1")
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait episode detail")

    def _step5_explain_start_button(self) -> None:
        """Locked pointer on TowerStartButton + dialog (tut_tower_05)."""
        log("Step: tut_tower_05 – explain TowerStartButton (happy dialog)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_tower_05, "tower dialog step 5 (happy)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait pointer unlock")
        snapshot(msg="Tutorial 5 TrialTower – completed")
