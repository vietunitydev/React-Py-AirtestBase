from airtest.core.api import *
from airtest.core.api import Template
from configs.settings import (
    DEFAULT_THRESHOLD,
    TIMEOUT,
    CLEAR_TEXT_KEYEVENT_COUNT,
    CLEAR_INPUT_PRE_TYPE_DELAY_SECONDS,
)

app_icon = Template(r"pages/images/tpl1776328961459.png")
home_view = Template(r"pages/images/tpl1776329195087.png")

setting_button = Template(r"pages/images/tpl1776305454423.png")
account_button = Template(r"pages/images/tpl1776305682167.png")
loggout_button = Template(r"pages/images/tpl1776305835660.png")
email_button = Template(r"pages/images/tpl1776305870570.png")
google_button = Template(r"pages/images/tpl1776305879732.png")
confirm_panel = Template(r"pages/images/tpl1776305987762.png")
loggout_button_panel_confirm = Template(r"pages/images/tpl1776308127367.png")
tabtostart_button = Template(r"pages/images/tpl1776306132157.png")
nem_recall_text = Template(r"pages/images/tpl1776306162061.png")
character_game_1 = Template(r"pages/images/tpl1776306174455.png")
age_panel = Template(r"pages/images/tpl1776306480780.png")
agree_button = Template(r"pages/images/tpl1776306640291.png", target_pos = 4)
continue_button = Template(r"pages/images/tpl1776306734574.png")
guest_button = Template(r"pages/images/tpl1776306776247.png")
guest_continue_confirm = Template(r"pages/images/tpl1776306995245.png")
skip_personal_test = Template(r"pages/images/tpl1776307209555.png")
skip_chat = Template(r"pages/images/tpl1776307159710.png")
home_with_tutorial = Template(r"pages/images/tpl1776307760992.png")

class BasePage:
    def __init__(self):
        ST.THRESHOLD = DEFAULT_THRESHOLD

    def wait_and_click(self, template, msg=""):
        """Wait for element to appear then click, with logging"""
        try:
            wait(template, timeout=TIMEOUT)
            touch(template)
            if msg:
                log(f"Clicked: {msg}")
        except TargetNotFoundError:
            snapshot(msg=f"Error: Failed to click {msg}")
            raise Exception(f"Element not found: {msg}")

    def clear_and_input(self, template, text_content, msg=""):
        """Click field, clear existing text, then type new input"""
        self.wait_and_click(template)
        sleep(CLEAR_INPUT_PRE_TYPE_DELAY_SECONDS)
        # Android-specific clear via keyevent
        for _ in range(CLEAR_TEXT_KEYEVENT_COUNT):
            keyevent("KEYCODE_DEL")
        text(text_content, enter=True)
        if msg:
            log(f"Typed: {text_content} into {msg}")

    def check_multiple_elements(self, main_element, *other_elements):
        """Check if main element and all other elements exist, then return the position of main element"""
        pos_main = exists(main_element)
        if pos_main:
            all_exist = all(exists(el) for el in other_elements)
            if all_exist:
                print("search all elements successfully")
                return pos_main, True
        print("not search all")
        return pos_main, False