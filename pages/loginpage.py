from airtest.core.api import *
from pages.basepage import *

class LoginPage(BasePage):
    # Login screen timing controls
    HOME_VIEW_WAIT_SECONDS = 3
    AFTER_START_DELAY_SECONDS = 0.5
    AFTER_AGE_PANEL_DELAY_SECONDS = 0.5
    AFTER_GUEST_CONFIRM_DELAY_SECONDS = 1
    AFTER_SKIP_PERSONAL_DELAY_SECONDS = 2
    FINAL_STABILIZE_DELAY_SECONDS = 3

    def __init__(self):
        super().__init__()

    def login(self):
        """Flow"""
        
        # 1. wait and click app_icon
        # self.wait_and_click(app_icon, "Click App Icon")
        
        # 2. sleep 3s, wait home_view
        sleep(self.HOME_VIEW_WAIT_SECONDS)
        wait(home_view)
        
        # 3. 
        pos_start, all_exist = self.check_multiple_elements(tabtostart_button, nem_recall_text, character_game_1)
        
        if pos_start and all_exist:
            touch(pos_start)
        else:
            snapshot(msg="not search all, retry click")
            if pos_start:
                touch(pos_start)
            else:
                self.wait_and_click(tabtostart_button, "Click Tab To Start")

        sleep(self.AFTER_START_DELAY_SECONDS)

        # 4. Check age_panel
        if exists(age_panel):
            touch(agree_button)
            touch(continue_button)

        sleep(self.AFTER_AGE_PANEL_DELAY_SECONDS)
        
        # 5. Guest button flow
        touch(guest_button)
        wait(guest_continue_confirm)
        touch(guest_button)

        sleep(self.AFTER_GUEST_CONFIRM_DELAY_SECONDS)
        
        # 6. Skip personal test
        self.wait_and_click(skip_personal_test, "Skip Personal Test")

        sleep(self.AFTER_SKIP_PERSONAL_DELAY_SECONDS)
        
        # 7. Skip chat
        self.wait_and_click(skip_chat, "Skip Chat")

        sleep(self.FINAL_STABILIZE_DELAY_SECONDS)

        # 8. Check home with tutorial
        if exists(home_with_tutorial):
            snapshot(msg="Guest login successfully", filename="home_tutorial.png")
