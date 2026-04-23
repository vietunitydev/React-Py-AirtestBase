from airtest.core.api import Template, log, snapshot, exists
from core.pages.basepage import BasePage

# ---------------------------------------------------------------------------
# Templates — all image assets for Tutorial 4: Card flow
# ---------------------------------------------------------------------------
tut_card_00          = Template("___")  # TODO: cap dialog "pointing" step 0
tut_card_01          = Template("___")  # TODO: cap dialog "pointing" step 1 + CardsToggle pointer
tut_card_02          = Template("___")  # TODO: cap dialog "pointing" beside AttributeIcon
tut_card_03          = Template("___")  # TODO: cap dialog "pointing" beside NameLevelRarityBlock
tut_card_04          = Template("___")  # TODO: cap dialog "pointing" beside AbilitiesTarget
tut_card_05          = Template("___")  # TODO: cap dialog "pointing" beside CardsCardDetailsStats
tut_card_06          = Template("___")  # TODO: cap dialog "pointing" before level step 8
tut_card_07          = Template("___")  # TODO: cap dialog beside TargetExpectedLevel step 11
tut_card_08          = Template("___")  # TODO: cap dialog "happy" step 12
tut_card_09          = Template("___")  # TODO: cap dialog "pointing" ascension step 13
tut_card_10          = Template("___")  # TODO: cap dialog "pointing" shards toggle step 14
btn_cards_toggle     = Template("___")  # TODO: cap CardsToggle button on nav bar
btn_card_item_1      = Template("___")  # TODO: cap CardsInventoryCardItem 1
btn_attribute_icon   = Template("___")  # TODO: cap AttributeIcon on card detail
btn_name_level_block = Template("___")  # TODO: cap NameLevelRarityBlock
btn_abilities_target = Template("___")  # TODO: cap AbilitiesTarget section
btn_cards_stats      = Template("___")  # TODO: cap CardsCardDetailsStats
btn_level_button     = Template("___")  # TODO: cap LevelButton on card page
btn_tutorial_box_1   = Template("___")  # TODO: cap TutorialBoxTarget (first EXP box)
btn_tutorial_box_2   = Template("___")  # TODO: cap TutorialBox2Target (second EXP box)
btn_ok               = Template("___")  # TODO: cap OkButton to confirm level up
btn_expected_level   = Template("___")  # TODO: cap TargetExpectedLevel display
btn_ascension        = Template("___")  # TODO: cap AscensionButton
btn_shards_toggle    = Template("___")  # TODO: cap LargeAscensionShardsToggle
btn_upgrade          = Template("___")  # TODO: cap UpgradeButton (last step, auto-advance)
overlay_continue     = Template("___")  # TODO: cap continue/overlay area


class Tutorial4CardPage(BasePage):
    """Page Object for Tutorial 4 – Card Detail, Leveling & Ascension.

    Mirrors the 16-step (0-15) flow in Tutorial_4_Card.cs.
    Guides the user through inspecting a card, leveling it up
    with EXP boxes and performing ascension.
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
        """Execute the full Card tutorial flow (steps 0-15)."""
        self._step0_intro_pointing()
        self._step1_navigate_cards_toggle()
        self._step2_tap_card_item()
        self._step3_explain_attribute()
        self._step4_explain_name_level()
        self._step5_explain_abilities()
        self._step6_explain_stats()
        self._step7_tap_level_button()
        self._step8_explain_level_tutorial_box()
        self._step9_tap_tutorial_box_2()
        self._step10_scroll_and_tap_ok()
        self._step11_explain_expected_level()
        self._step12_dialog_happy()
        self._step13_tap_ascension()
        self._step14_explain_shards_toggle()
        self._step15_tap_upgrade()

    # ------------------------------------------------------------------
    # Private step methods
    # ------------------------------------------------------------------

    def _step0_intro_pointing(self) -> None:
        """Show pointing dialog (tut_card_00) depending on current view."""
        log("Step: tut_card_00 – intro pointing dialog")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_card_00, "card dialog step 0 (pointing)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step1_navigate_cards_toggle(self) -> None:
        """Wait for Home/StoryMain view, show dialog (tut_card_01) + tap CardsToggle."""
        log("Step: tut_card_01 – navigate to Cards via CardsToggle")
        self.wait_and_click(btn_cards_toggle, "CardsToggle")
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait cards inventory")

    def _step2_tap_card_item(self) -> None:
        """Pointer on CardsInventoryCardItem 1 – tap to open card detail."""
        log("Step: tap CardsInventoryCardItem 1")
        self.wait_and_click(btn_card_item_1, "CardsInventoryCardItem 1")
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait card detail")

    def _step3_explain_attribute(self) -> None:
        """Locked pointer on AttributeIcon + dialog (tut_card_02) – tap continue."""
        log("Step: tut_card_02 – explain AttributeIcon")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_card_02, "card dialog step 3 – attribute icon")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step4_explain_name_level(self) -> None:
        """Locked pointer on NameLevelRarityBlock + dialog (tut_card_03) – tap continue."""
        log("Step: tut_card_03 – explain NameLevelRarityBlock")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_card_03, "card dialog step 4 – name/level block")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step5_explain_abilities(self) -> None:
        """Locked pointer on AbilitiesTarget + dialog (tut_card_04) – tap continue."""
        log("Step: tut_card_04 – explain AbilitiesTarget")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_card_04, "card dialog step 5 – abilities")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step6_explain_stats(self) -> None:
        """Locked pointer on CardsCardDetailsStats + dialog (tut_card_05)."""
        log("Step: tut_card_05 – explain CardsCardDetailsStats")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_card_05, "card dialog step 6 – stats")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step7_tap_level_button(self) -> None:
        """Pointer on LevelButton – tap to open level-up screen."""
        log("Step: tap LevelButton")
        self.wait_and_click(btn_level_button, "LevelButton")
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait level-up screen")

    def _step8_explain_level_tutorial_box(self) -> None:
        """Dialog (tut_card_06) + pointer on TutorialBoxTarget – tap continue."""
        log("Step: tut_card_06 – explain TutorialBoxTarget (EXP box 1)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_card_06, "card dialog step 8 – EXP box 1")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step9_tap_tutorial_box_2(self) -> None:
        """Pointer on TutorialBox2Target – tap second EXP box."""
        log("Step: tap TutorialBox2Target (EXP box 2)")
        self.wait_and_click(btn_tutorial_box_2, "TutorialBox2Target")
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait scroll")

    def _step10_scroll_and_tap_ok(self) -> None:
        """Scroll ScrollViewTarget to bottom then tap OkButton to confirm level up."""
        log("Step: scroll to bottom + tap OkButton")
        self.wait_and_click(btn_ok, "OkButton")
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait level up result")

    def _step11_explain_expected_level(self) -> None:
        """Scroll back to top + pointer on TargetExpectedLevel + dialog (tut_card_07)."""
        log("Step: tut_card_07 – explain TargetExpectedLevel")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_card_07, "card dialog step 11 – expected level")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step12_dialog_happy(self) -> None:
        """Show happy dialog (tut_card_08) – tap overlay to continue."""
        log("Step: tut_card_08 – happy dialog after level up")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait dialog to show")
        self.wait_and_click(tut_card_08, "card dialog step 12 (happy)")
        self.sleep(self.AFTER_DIALOG_DELAY_SECONDS, reason="wait overlay clickable")

    def _step13_tap_ascension(self) -> None:
        """Dialog (tut_card_09) + pointer on AscensionButton – tap to open ascension."""
        log("Step: tut_card_09 – tap AscensionButton")
        self.wait_and_click(btn_ascension, "AscensionButton")
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait ascension screen")

    def _step14_explain_shards_toggle(self) -> None:
        """Dialog (tut_card_10) + pointer on LargeAscensionShardsToggle."""
        log("Step: tut_card_10 – tap LargeAscensionShardsToggle")
        self.wait_and_click(btn_shards_toggle, "LargeAscensionShardsToggle")
        self.sleep(self.AFTER_STEP_PAUSE_SECONDS, reason="wait upgrade button")

    def _step15_tap_upgrade(self) -> None:
        """Pointer on UpgradeButton – tap to complete ascension (last step, auto-advance)."""
        log("Step: tap UpgradeButton to complete Card tutorial")
        self.wait_and_click(btn_upgrade, "UpgradeButton")
        snapshot(msg="Tutorial 4 Card – completed")
