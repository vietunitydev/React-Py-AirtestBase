from airtest.core.api import Template, log, snapshot, exists
from core.pages.basepage import BasePage

# ---------------------------------------------------------------------------
# Templates — all image assets for Tutorial 2: Team Setup flow
# ---------------------------------------------------------------------------
tut_setup_01         = Template("___")  # TODO: cap dialog "excited" step 0
tut_setup_02         = Template("___")  # TODO: cap dialog "sad" before episode step 4
tut_setup_03         = Template("___")  # TODO: cap dialog "waving" step 5
tut_setup_04         = Template("___")  # TODO: cap dialog "angry" on ChooseTeam view step 8
tut_setup_05         = Template("___")  # TODO: cap dialog "excited" on ChooseTeam step 9
tut_setup_06         = Template("___")  # TODO: cap dialog "excited" after adding card step 11
tut_setup_07         = Template("___")  # TODO: cap dialog "excited" after card swap step 15
btn_nem              = Template("___")  # TODO: cap NEMButton
btn_main_story       = Template("___")  # TODO: cap MainStoryToggle
btn_chapter_story_1  = Template("___")  # TODO: cap ChapterSwitchButtons Story 1
btn_episode_item     = Template("___")  # TODO: cap EpisodeItem row
btn_start_episode_yes = Template("___")  # TODO: cap StartEpisodeYesButton
btn_card_slot_4      = Template("___")  # TODO: cap Card slot (4) or AddCardButton (4)
btn_card_mini_4      = Template("___")  # TODO: cap CardMini (4) in card picker
btn_card_mini_0      = Template("___")  # TODO: cap CardMini (0) replacement card
btn_confirm_team     = Template("___")  # TODO: cap ConfirmButtonTeam
btn_start_team       = Template("___")  # TODO: cap StartButtonTeam (last step, auto-advance)
overlay_continue     = Template("___")  # TODO: cap continue/overlay area


class Tutorial2TeamSetupPage(BasePage):
    """Page Object for Tutorial 2 – Team Setup.

    Mirrors the 17-step (0-16) flow in Tutorial_2_TeamSetup.cs.
    Guides the user from home → episode selection → ChooseTeam →
    add/swap cards → confirm and start.
    """

    # Timing constants
    AFTER_DIALOG_DELAY_SECONDS  = 0.1
    AFTER_STEP_PAUSE_SECONDS    = 0.5
    WAIT_VIEW_POLL_SECONDS      = 0.5
    WAIT_TARGET_SECONDS         = 3

    def __init__(self) -> None:
        super().__init__()

    # ------------------------------------------------------------------
    # Public entry point
    # ------------------------------------------------------------------

    def run_flow(self) -> None:
        """Execute the full Team Setup tutorial flow (steps 0-16)."""
        self._step0_intro_excited()
        self._step1_tap_nem_button()
        self._step2_select_main_story()
        self._step3_navigate_to_episode()
        self._step4_dialog_sad()
        self._step5_dialog_waving()
        self._step6_tap_episode()
        self._step7_tap_start_yes()
        self._step8_wait_choose_team_angry()
        self._step9_explain_excited()
        self._step10_tap_card_slot_4()
        self._step11_explain_add_card()
        self._step12_tap_card_mini_4()
        self._step13_tap_card_mini_0()
        self._step14_tap_confirm_team()
        self._step15_wait_choose_team_excited()
        self._step16_tap_start_team()

    # ------------------------------------------------------------------
    # Private step methods
    # ------------------------------------------------------------------

    def _step0_intro_excited(self) -> None:
        """Show excited icon dialog (tut_setup_01) – tap overlay to continue."""
        log("Step: tut_setup_01 – excited intro dialog")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_setup_01, "setup dialog step 0 (excited)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step1_tap_nem_button(self) -> None:
        """Pointer on NEMButton – tap to open NEM menu."""
        log("Step: tap NEMButton")
        self.wait_and_click(btn_nem, "NEMButton")
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait NEM screen")

    def _step2_select_main_story(self) -> None:
        """Auto-select MainStoryToggle (programmatic) – wait for story screen."""
        log("Step: select MainStoryToggle")
        if exists(btn_main_story):
            self.wait_and_click(btn_main_story, "MainStoryToggle")
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait story screen")

    def _step3_navigate_to_episode(self) -> None:
        """If EpisodeItem already visible advance; else tap ChapterSwitchButtons Story 1."""
        log("Step: navigate to episode or chapter switch")
        if exists(btn_episode_item):
            self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="episode already visible")
        else:
            self.wait_and_click(btn_chapter_story_1, "ChapterSwitchButtons Story 1")
            self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait chapter switch")

    def _step4_dialog_sad(self) -> None:
        """Show sad icon dialog (tut_setup_02) – tap overlay to continue."""
        log("Step: tut_setup_02 – sad dialog before episode")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_setup_02, "setup dialog step 4 (sad)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step5_dialog_waving(self) -> None:
        """Show waving icon dialog (tut_setup_03) – tap overlay to continue."""
        log("Step: tut_setup_03 – waving dialog")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_setup_03, "setup dialog step 5 (waving)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step6_tap_episode(self) -> None:
        """Pointer on EpisodeItem – tap to open episode detail."""
        log("Step: tap EpisodeItem")
        self.wait_and_click(btn_episode_item, "EpisodeItem")
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait episode detail")

    def _step7_tap_start_yes(self) -> None:
        """Pointer on StartEpisodeYesButton – confirm episode start."""
        log("Step: tap StartEpisodeYesButton")
        self.wait_and_click(btn_start_episode_yes, "StartEpisodeYesButton")
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait ChooseTeam view")

    def _step8_wait_choose_team_angry(self) -> None:
        """Wait for ChooseTeam view, then show angry dialog (tut_setup_04)."""
        log("Step: wait ChooseTeam + tut_setup_04 angry dialog")
        from airtest.core.api import wait
        wait(tut_setup_04, timeout=10)
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_setup_04, "setup dialog step 8 (angry)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step9_explain_excited(self) -> None:
        """Show excited icon dialog (tut_setup_05) – tap overlay to continue."""
        log("Step: tut_setup_05 – excited explanation dialog")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_setup_05, "setup dialog step 9 (excited)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step10_tap_card_slot_4(self) -> None:
        """Pointer on Card (4) or AddCardButton (4) – tap empty slot."""
        log("Step: tap card slot 4 (add card)")
        if exists(btn_card_slot_4):
            self.wait_and_click(btn_card_slot_4, "Card slot (4)")
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait card picker")

    def _step11_explain_add_card(self) -> None:
        """Show excited dialog (tut_setup_06) after card picker opens."""
        log("Step: tut_setup_06 – explain add card dialog")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_setup_06, "setup dialog step 11 (excited add card)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step12_tap_card_mini_4(self) -> None:
        """Pointer on CardMini (4) – select the 5th card."""
        log("Step: tap CardMini (4)")
        self.wait_and_click(btn_card_mini_4, "CardMini (4)")
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait card selected")

    def _step13_tap_card_mini_0(self) -> None:
        """Pointer on CardMini (0) – select 1st card to replace."""
        log("Step: tap CardMini (0)")
        self.wait_and_click(btn_card_mini_0, "CardMini (0)")
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait card swap")

    def _step14_tap_confirm_team(self) -> None:
        """Pointer on ConfirmButtonTeam – confirm the card selection."""
        log("Step: tap ConfirmButtonTeam")
        self.wait_and_click(btn_confirm_team, "ConfirmButtonTeam")
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait ChooseTeam again")

    def _step15_wait_choose_team_excited(self) -> None:
        """Wait for ChooseTeam again, then show excited dialog (tut_setup_07)."""
        log("Step: wait ChooseTeam + tut_setup_07 excited dialog")
        from airtest.core.api import wait
        wait(tut_setup_07, timeout=10)
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_setup_07, "setup dialog step 15 (excited swap)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step16_tap_start_team(self) -> None:
        """Pointer on StartButtonTeam – start the battle (last step, auto-advance)."""
        log("Step: tap StartButtonTeam to complete Team Setup tutorial")
        self.wait_and_click(btn_start_team, "StartButtonTeam")
        snapshot(msg="Tutorial 2 TeamSetup – completed")
