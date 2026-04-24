from airtest.core.api import Template, touch, wait, log, snapshot, exists
from core.pages.basepage import BasePage
# ---------------------------------------------------------------------------
# Templates — all image assets for Tutorial 2: Team Setup flow
# ---------------------------------------------------------------------------
tut_setup_01         = Template("core/pages/images/tut2_text1.png")  # TODO: cap dialog "excited" step 0
tut_setup_02         = Template("core/pages/images/tut2_text2.png")  # TODO: cap dialog "sad" before episode step 4
tut_setup_03         = Template("core/pages/images/tut2_text3.png")  # TODO: cap dialog "waving" step 5
tut_setup_04         = Template("core/pages/images/tut2_text4.png")  # TODO: cap dialog "angry" on ChooseTeam view step 8
tut_setup_05         = Template("core/pages/images/tut2_text5.png")  # TODO: cap dialog "excited" on ChooseTeam step 9
tut_setup_06         = Template("core/pages/images/tut2_text6.png")  # TODO: cap dialog "excited" after adding card step 11
tut_setup_07         = Template("core/pages/images/tut2_text7.png")  # TODO: cap dialog "excited" after card swap step 15
btn_nem              = Template("core/pages/images/tut2_nembtn.png")  # TODO: cap NEMButton
btn_main_story       = Template("___")  # TODO: cap MainStoryToggle
btn_chapter_story_1  = Template("core/pages/images/tut2_chap1.png")  # TODO: cap ChapterSwitchButtons Story 1
btn_episode_item     = Template("core/pages/images/tut2_episode.png")  # TODO: cap EpisodeItem row
btn_start_episode_yes = Template("core/pages/images/tut2_yes.png")  # TODO: cap StartEpisodeYesButton
btn_skip = Template("core/pages/images/tut2_skip.png")
btn_card_slot_4      = Template("core/pages/images/tut2_card_slot4.png")  # TODO: cap Card slot (4) or AddCardButton (4)
btn_card_mini_4      = Template("core/pages/images/tut2_card_mini4.png")  # TODO: cap CardMini (4) in card picker
btn_card_mini_0      = Template("core/pages/images/tut2_card_mini0.png")  # TODO: cap CardMini (0) replacement card
btn_confirm_team     = Template("core/pages/images/tut2_comfirm.png")  # TODO: cap ConfirmButtonTeam
btn_start_team       = Template("core/pages/images/tut2_start.png")  # TODO: cap StartButtonTeam (last step, auto-advance)
overlay_continue     = Template("core/pages/images/tap_to_continue_btn.png")  # TODO: cap continue/overlay area

tabtostart_button = Template(r"core/pages/images/tpl1776306132157.png")
nem_recall_text = Template(r"core/pages/images/tpl1776306162061.png")
character_game_1 = Template(r"core/pages/images/tpl1776306174455.png")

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
        self._tap_to_start()
        self._step0_intro_excited()
        self._step1_tap_nem_button()
        self._step3_navigate_to_episode()
        self._step4_dialog_sad()
        self._step4_dialog_sad2()
        self._step6_tap_episode()
        self._step7_tap_start_yes()
        self._step7_tap_skip()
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
        self.sleep(3, reason="wait dialog to show")
        # text
        wait(tut_setup_01, timeout=10)
        # btn ok
        touch(overlay_continue)
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step1_tap_nem_button(self) -> None:
        """Pointer on NEMButton – tap to open NEM menu."""
        log("Step: tap NEMButton")
        self.sleep(3, reason="wait dialog to show")
        # btn nem
        touch(btn_nem)
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait NEM screen")

    def _step3_navigate_to_episode(self) -> None:
        """If EpisodeItem already visible advance; else tap ChapterSwitchButtons Story 1."""
        log("Step: navigate to episode or chapter switch")
        self.sleep(2, reason="wait chapter to show")
        wait(btn_chapter_story_1, timeout=10)
        touch(btn_chapter_story_1)
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait episode")

    def _step4_dialog_sad(self) -> None:
        """Show sad icon dialog (tut_setup_02) – tap overlay to continue."""
        log("Step: tut_setup_02 – sad dialog before episode")
        self.sleep(3, reason="wait dialog to show")
        # text
        wait(tut_setup_02, timeout=10)
        # btn ok
        touch(overlay_continue)
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")
    
    def _step4_dialog_sad2(self) -> None:
        """Show sad icon dialog (tut_setup_02) – tap overlay to continue."""
        log("Step: tut_setup_02 – sad dialog before episode")
        self.sleep(3, reason="wait dialog to show")
        # text
        wait(tut_setup_03, timeout=10)
        # btn ok
        touch(overlay_continue)
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step6_tap_episode(self) -> None:
        """Pointer on EpisodeItem – tap to open episode detail."""
        log("Step: tap EpisodeItem")
        self.sleep(2, reason="wait episode")
        wait(btn_episode_item, timeout=10)
        touch(btn_episode_item)
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait episode detail")

    def _step7_tap_start_yes(self) -> None:
        """Pointer on StartEpisodeYesButton – confirm episode start."""
        log("Step: tap StartEpisodeYesButton")
        self.sleep(1, reason="wait start episode yes button")
        wait(btn_start_episode_yes, timeout=10)
        touch(btn_start_episode_yes)
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait ChooseTeam view")

    def _step7_tap_skip(self) -> None:
        """Pointer on SkipButton – confirm episode start."""
        log("Step: tap SkipButton")
        self.sleep(1, reason="wait skip button")
        wait(btn_skip, timeout=10)
        touch(btn_skip)
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait ChooseTeam view")

    def _step8_wait_choose_team_angry(self) -> None:
        """Wait for ChooseTeam view, then show angry dialog (tut_setup_04)."""
        log("Step: wait ChooseTeam + tut_setup_04 angry dialog")
        self.sleep(3, reason="wait choose team angry dialog")
        wait(tut_setup_04, timeout=10)
        touch(overlay_continue)
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step9_explain_excited(self) -> None:
        """Show excited icon dialog (tut_setup_05) – tap overlay to continue."""
        log("Step: tut_setup_05 – excited explanation dialog")
        self.sleep(3, reason="wait dialog to show")
        wait(tut_setup_05, timeout=10)
        touch(overlay_continue)
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step10_tap_card_slot_4(self) -> None:
        """Pointer on Card (4) or AddCardButton (4) – tap empty slot."""
        log("Step: tap card slot 4 (add card)")
        self.sleep(2, reason="wait card slot")
        wait(btn_card_slot_4, timeout=10)
        touch(btn_card_slot_4)
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait card picker")

    def _step11_explain_add_card(self) -> None:
        """Show excited dialog (tut_setup_06) after card picker opens."""
        log("Step: tut_setup_06 – explain add card dialog")
        self.sleep(3, reason="wait dialog to show")
        wait(tut_setup_06, timeout=10)
        touch(overlay_continue)
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step12_tap_card_mini_4(self) -> None:
        """Pointer on CardMini (4) – select the 5th card."""
        log("Step: tap CardMini (4)")
        self.sleep(2, reason="wait card mini")
        wait(btn_card_mini_4, timeout=10)
        touch(btn_card_mini_4)
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait card selected")

    def _step13_tap_card_mini_0(self) -> None:
        """Pointer on CardMini (0) – select 1st card to replace."""
        log("Step: tap CardMini (0)")
        self.sleep(2, reason="wait card mini")
        wait(btn_card_mini_0, timeout=10)
        touch(btn_card_mini_0)
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait card swap")

    def _step14_tap_confirm_team(self) -> None:
        """Pointer on ConfirmButtonTeam – confirm the card selection."""
        log("Step: tap ConfirmButtonTeam")
        self.sleep(2, reason="wait confirm team button")
        wait(btn_confirm_team, timeout=10)
        touch(btn_confirm_team)
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait ChooseTeam again")

    def _step15_wait_choose_team_excited(self) -> None:
        """Wait for ChooseTeam again, then show excited dialog (tut_setup_07)."""
        log("Step: wait ChooseTeam + tut_setup_07 excited dialog")
        self.sleep(3, reason="wait dialog to show")
        wait(tut_setup_07, timeout=10)
        touch(overlay_continue)
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step16_tap_start_team(self) -> None:
        """Pointer on StartButtonTeam – start the battle (last step, auto-advance)."""
        log("Step: tap StartButtonTeam to complete Team Setup tutorial")
        self.sleep(3, reason="wait start button")
        wait(btn_start_team, timeout=10)
        touch(btn_start_team)
        snapshot(msg="Tutorial 2 TeamSetup – completed")
    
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