from airtest.core.api import Template, log, snapshot, exists
from core.pages.basepage import BasePage

# ---------------------------------------------------------------------------
# Templates — all image assets for Tutorial 3: Combat flow
# ---------------------------------------------------------------------------
tut_combat_01       = Template("___")  # TODO: cap dialog "panicked" step 0
tut_combat_02       = Template("___")  # TODO: cap dialog "pointing" beside BattleTurnOrder
tut_combat_03       = Template("___")  # TODO: cap dialog "pointing" step 2
tut_combat_04       = Template("___")  # TODO: cap dialog "pointing" before attack step 3
tut_combat_05       = Template("___")  # TODO: cap dialog "excited" step 4
tut_combat_06       = Template("___")  # TODO: cap dialog "pointing" beside enemy step 5
tut_combat_07       = Template("___")  # TODO: cap dialog "pointing" beside ability step 6
tut_combat_09       = Template("___")  # TODO: cap dialog "pointing" beside ultimate step 7
tut_combat_11       = Template("___")  # TODO: cap dialog "pointing" TargetCharacterStatusBar step 8
tut_combat_12       = Template("___")  # TODO: cap dialog "pointing" status bar step 9
tut_combat_13       = Template("___")  # TODO: cap dialog "pointing" BattleCardsManager step 11
tut_combat_14       = Template("___")  # TODO: cap dialog "pointing" BattleCardsManager step 12
tut_combat_15       = Template("___")  # TODO: cap dialog "pointing" TargetCharacterStatusBar step 13
tut_combat_16       = Template("___")  # TODO: cap dialog "panicked" status bar step 14
tut_combat_17       = Template("___")  # TODO: cap dialog "excited" final step 15
btn_turn_order      = Template("___")  # TODO: cap BattleTurnOrder UI element
btn_attack          = Template("___")  # TODO: cap BattleAttackButton
btn_enemy_center    = Template("___")  # TODO: cap EnemyCenterRight target
btn_ability         = Template("___")  # TODO: cap BattleAbilityButton
btn_ultimate        = Template("___")  # TODO: cap BattleUltimateButton
target_status_bar   = Template("___")  # TODO: cap TargetCharacterStatusBar
battle_cards_mgr    = Template("___")  # TODO: cap BattleCardsManager

tabtostart_button = Template(r"core/pages/images/tpl1776306132157.png")
nem_recall_text = Template(r"core/pages/images/tpl1776306162061.png")
character_game_1 = Template(r"core/pages/images/tpl1776306174455.png")

class Tutorial3CombatPage(BasePage):
    """Page Object for Tutorial 3 – Combat.

    Mirrors the 16-step (0-15) flow in Tutorial_3_Combat.cs.
    Walks the player through turn order, attack, skills, ultimate,
    status bars, and battle cards during their first combat encounter.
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
        """Execute the full Combat tutorial flow (steps 0-15)."""
        self._step0_intro_panicked()
        self._step1_explain_turn_order()
        self._step2_explain_pointing()
        self._step3_prompt_attack()
        self._step4_tap_attack()
        self._step5_select_enemy()
        self._step6_prompt_ability()
        self._step7_prompt_ultimate()
        self._step8_explain_status_bar()
        self._step9_tap_status_bar()
        self._step10_tap_cards_manager()
        self._step11_explain_cards_manager()
        self._step12_explain_cards_manager_2()
        self._step13_explain_status_bar_2()
        self._step14_explain_status_bar_panicked()
        self._step15_conclude_excited()

    # ------------------------------------------------------------------
    # Private step methods
    # ------------------------------------------------------------------

    def _step0_intro_panicked(self) -> None:
        """Show panicked icon dialog (tut_combat_01) – tap overlay to continue."""
        log("Step: tut_combat_01 – panicked intro dialog")
        self.sleep(3, reason="wait dialog to show")
        wait(tut_combat_01, timeout=10)
        touch(tut_combat_01_btn)
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step1_explain_turn_order(self) -> None:
        """Point to BattleTurnOrder + locked pointer + dialog (tut_combat_02)."""
        log("Step: tut_combat_02 – explain BattleTurnOrder")
        self.sleep(3, reason="wait dialog to show")
        wait(tut_combat_02, timeout=10)
        touch(tut_combat_02_btn)
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step2_explain_pointing(self) -> None:
        """Show pointing dialog (tut_combat_03) – tap overlay to continue."""
        log("Step: tut_combat_03 – pointing explanation dialog")
        self.sleep(3, reason="wait dialog to show")
        wait(tut_combat_03, timeout=10)
        touch(tut_combat_03_btn)
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step3_prompt_attack(self) -> None:
        """Dialog (tut_combat_04) then pointer on BattleAttackButton (no hide, tap to advance)."""
        log("Step: tut_combat_04 – prompt tap attack button")
        self.sleep(3, reason="wait dialog to show")
        wait(tut_combat_04, timeout=10)
        touch(tut_combat_04_btn)
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait attack button")

    def _step4_tap_attack(self) -> None:
        """Pointer on BattleAttackButton – actually tap to perform attack."""
        log("Step: tap BattleAttackButton")
        self.sleep(2, reason="wait attack button")
        wait(btn_attack, timeout=10)
        touch(btn_attack)
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait target selection")

    def _step5_select_enemy(self) -> None:
        """Dialog (tut_combat_06) + pointer on EnemyCenterRight – tap to select enemy."""
        log("Step: tut_combat_06 – tap EnemyCenterRight")
        self.sleep(3, reason="wait dialog to show")
        wait(btn_enemy_center, timeout=10)
        touch(btn_enemy_center)
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait ability prompt")

    def _step6_prompt_ability(self) -> None:
        """Dialog (tut_combat_07) + pointer on BattleAbilityButton."""
        log("Step: tut_combat_07 – prompt BattleAbilityButton")
        self.sleep(5, reason="wait dialog to show")
        wait(tut_combat_07, timeout=10)
        touch(tut_combat_07_btn)
        self.sleep(2, reason="wait ability button")

    def _step7_prompt_ultimate(self) -> None:
        """Dialog (tut_combat_09) + pointer on BattleUltimateButton."""
        log("Step: tut_combat_09 – prompt BattleUltimateButton")
        self.sleep(5, reason="wait dialog to show")
        wait(tut_combat_09, timeout=10)
        touch(tut_combat_09_btn)
        self.sleep(2, reason="wait ultimate button")

    def _step8_explain_status_bar(self) -> None:
        """Dialog (tut_combat_11) + pointer on TargetCharacterStatusBar."""
        log("Step: tut_combat_11 – explain TargetCharacterStatusBar")
        self.sleep(3, reason="wait dialog to show")
        wait(tut_combat_11, timeout=10)
        touch(tut_combat_11_btn)
        self.sleep(2, reason="wait status bar")

    def _step9_tap_status_bar(self) -> None:
        """Dialog (tut_combat_12) + tap TargetCharacterStatusBar to advance."""
        log("Step: tut_combat_12 – tap TargetCharacterStatusBar")
        self.sleep(3, reason="wait dialog to show")
        wait(target_status_bar, timeout=10)
        touch(target_status_bar)
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait cards manager")

    def _step10_tap_cards_manager(self) -> None:
        """Pointer on BattleCardsManager – tap to advance."""
        log("Step: tap BattleCardsManager (step 10)")
        self.wait_and_click(battle_cards_mgr, "BattleCardsManager step 10")
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait next step")

    def _step11_explain_cards_manager(self) -> None:
        """Pointer (locked) + dialog (tut_combat_13) explaining cards manager."""
        log("Step: tut_combat_13 – explain BattleCardsManager (step 11)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_combat_13, "combat dialog step 11 – cards manager")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait unlock")

    def _step12_explain_cards_manager_2(self) -> None:
        """Pointer (locked) + dialog (tut_combat_14) explaining cards manager further."""
        log("Step: tut_combat_14 – explain BattleCardsManager (step 12)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_combat_14, "combat dialog step 12 – cards manager 2")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait unlock")

    def _step13_explain_status_bar_2(self) -> None:
        """Pointer (locked) + dialog (tut_combat_15) explaining status bar."""
        log("Step: tut_combat_15 – explain TargetCharacterStatusBar (step 13)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_combat_15, "combat dialog step 13 – status bar 2")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step14_explain_status_bar_panicked(self) -> None:
        """Pointer (locked) + dialog (tut_combat_16) panicked status bar explanation."""
        log("Step: tut_combat_16 – panicked status bar dialog (step 14)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_combat_16, "combat dialog step 14 – panicked status bar")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step15_conclude_excited(self) -> None:
        """Final dialog (tut_combat_17) exciting conclusion – tap overlay to finish."""
        log("Step: tut_combat_17 – excited conclusion dialog (step 15)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_combat_17, "combat dialog step 15 – conclusion")
        snapshot(msg="Tutorial 3 Combat – completed")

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