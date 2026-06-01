from airtest.core.api import Template, touch, wait, sleep, exists, snapshot, log, assert_exists
from core.pages.basepage import BasePage

# ---------------------------------------------------------------------------
# Templates — all image assets for Tutorial 0: Welcome flow
# ---------------------------------------------------------------------------
tut_welcome_01       = Template("core/pages/images/tpl1776915875528.png")  # TODO: cap dialog "sleeping" icon step 0
tut_welcome_02       = Template("core/pages/images/tpl1776915875528.png")  # TODO: cap dialog "puzzled" icon step 1
tut_welcome_03       = Template("core/pages/images/tpl1776915875528.png")  # TODO: cap dialog "waving" icon step 2
tut_welcome_04       = Template("___")  # TODO: cap dialog "pointing" icon step 3
tut_welcome_05       = Template("___")  # TODO: cap dialog pointing ChapterSwitch step 5
tut_welcome_06       = Template("___")  # TODO: cap dialog EpisodeItem step 6
btn_nem              = Template("core/pages/images/tpl1776916172486.png")  # TODO: cap NEMButton on main screen
# btn_main_story       = Template("core/pages/images/tpl1776916214638.png")  # TODO: cap MainStoryToggle
btn_chapter_story_1  = Template("core/pages/images/tpl1776916214638.png")  # TODO: cap ChapterSwitchButtons Story 1
btn_episode_item     = Template("core/pages/images/tpl1776916301780.png")  # TODO: cap EpisodeItem row
btn_start_episode_yes = Template("core/pages/images/tpl1776916329683.png")  # TODO: cap StartEpisodeYesButton
skip     = Template("core/pages/images/tpl1776916352912.png")  # TODO: cap continue button / overlay clickable area

tabtostart_button = Template(r"core/pages/images/tpl1776306132157.png")
nem_recall_text = Template(r"core/pages/images/tpl1776306162061.png")
character_game_1 = Template(r"core/pages/images/tpl1776306174455.png")

class Tutorial0WelcomePage(BasePage):
    """Page Object for Tutorial 0 – Welcome.

    Mirrors the 8-step (0-7) flow defined in Tutorial_0_Welcome.cs.
    Steps 0-2 show dialog + tap overlay to advance.
    Steps 3-7 guide the user through navigating to the first episode.
    """

    # Timing constants
    AFTER_DIALOG_DELAY_SECONDS   = 1
    AFTER_STEP_PAUSE_SECONDS     = 2
    WAIT_TARGET_SECONDS          = 3

    def __init__(self) -> None:
        super().__init__()

    # ------------------------------------------------------------------
    # Public entry point
    # ------------------------------------------------------------------

    def run_flow(self) -> None:
        """Execute the full Welcome tutorial flow (steps 0-8)."""
        self._tap_to_start()
        self._step0_intro_sleeping()
        self._step1_intro_puzzled()
        self._step2_intro_waving()
        self._step3_point_nem_button()
        self._step4_select_main_story()
        self._step5_point_chapter()
        self._step6_point_episode()
        self._step7_start_episode()
        self._step8_skip()

    # ------------------------------------------------------------------
    # Private step methods
    # ------------------------------------------------------------------

    def _step0_intro_sleeping(self) -> None:
        """Show sleeping icon dialog (tut_welcome_01) and tap overlay to continue."""
        log("Step: tut_welcome_01 – sleeping icon dialog")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        wait(tut_welcome_01, timeout=60)
        touch(tut_welcome_01)
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step1_intro_puzzled(self) -> None:
        """Show puzzled icon dialog (tut_welcome_02) and tap overlay to continue."""
        log("Step: tut_welcome_02 – puzzled icon dialog")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        wait(tut_welcome_02, timeout=20)
        touch(tut_welcome_02)
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step2_intro_waving(self) -> None:
        """Show waving icon dialog (tut_welcome_03) and tap overlay to continue."""
        log("Step: tut_welcome_03 – waving icon dialog")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        wait(tut_welcome_03, timeout=20)
        touch(tut_welcome_03)
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step3_point_nem_button(self) -> None:
        """Pointer appears on NEMButton – tap it to advance."""
        log("Step: tut_welcome_04 – tap NEMButton")
        sleep(3)
        wait(btn_nem, timeout=20)
        touch(btn_nem)
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait navigation")

    def _step4_select_main_story(self) -> None:
        """Auto-select MainStoryToggle (programmatic in CS) – wait for view change."""
        # log("Step: auto-select MainStoryToggle")
        #if exists(btn_main_story):
         #   self.wait_and_click(btn_main_story, "MainStoryToggle")
        #self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait story screen")

    def _step5_point_chapter(self) -> None:
        """Dialog (tut_welcome_05) + pointer on ChapterSwitchButtons Story 1."""
        log("Step: tut_welcome_05 – point ChapterSwitchButtons Story 1")
        sleep(3)
        wait(btn_chapter_story_1, timeout=20)
        touch(btn_chapter_story_1)
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait chapter screen")

    def _step6_point_episode(self) -> None:
        """Dialog (tut_welcome_06) + pointer on EpisodeItem."""
        log("Step: tut_welcome_06 – tap EpisodeItem")
        sleep(3)
        wait(btn_episode_item, timeout=20)
        touch(btn_episode_item)
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait episode detail")

    def _step7_start_episode(self) -> None:
        """Pointer on StartEpisodeYesButton – auto-advance (last step)."""
        log("Step: tap StartEpisodeYesButton to complete Welcome tutorial")
        sleep(3)
        wait(btn_start_episode_yes, timeout=20)
        touch(btn_start_episode_yes)
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait episode detail")

    def _step8_skip(self) -> None:
        """Pointer on Skip – auto-advance (last step)."""
        log("Step: tap Skip to complete Welcome tutorial")
        sleep(2)
        wait(skip, timeout=20)
        touch(skip)
        snapshot(msg="Tutorial 0 Welcome – completed")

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