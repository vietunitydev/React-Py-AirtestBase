# SPEC FLOW: Guest Login

**Feature:** User đăng nhập dưới dạng Guest Account để vào Home screen  
**Screen(s):** SplashScreen → TapToStartScreen → AgePanelScreen → GuestLoginScreen → OnboardingScreen → HomeScreen  
**Author:** *[tester name]*  
**Date:** 2026-04-20  
**Version:** `1.0`

> 📌 **Trạng thái:** `VERIFIED` — Tester đã xác nhận flow đúng. Sẵn sàng để AI gen code.

---

## 1. Preconditions

- App đã được cài đặt trên thiết bị Android.
- Thiết bị kết nối ADB và URI đã cấu hình trong `ide/config.json`.
- App chưa đăng nhập (cold start / fresh state).

---

## 2. UI Elements Map

| # | Element Name | Type | Description | Template Path |
|---|--------------|------|-------------|---------------|
| 1 | `home_view` | Screen | Màn hình home ban đầu khi app khởi động | `Template("___")` |
| 2 | `tabtostart_button` | Button | Nút "Tap to Start" ở giữa màn hình | `Template("___")` |
| 3 | `nem_recall_text` | Label | Logo text "NEM Recall" — xác nhận đúng màn hình | `Template("___")` |
| 4 | `character_game_1` | Image | Nhân vật game hiển thị trên splash | `Template("___")` |
| 5 | `age_panel` | Panel | Panel xác nhận tuổi (pop-up) | `Template("___")` |
| 6 | `agree_button` | Button | Nút "Agree" trong age panel | `Template("___")` |
| 7 | `continue_button` | Button | Nút "Continue" sau khi agree | `Template("___")` |
| 8 | `guest_button` | Button | Nút "Guest" trên màn login | `Template("___")` |
| 9 | `guest_continue_confirm` | Button | Nút xác nhận "Continue as Guest" | `Template("___")` |
| 10 | `skip_personal_test` | Button | Nút skip bài test tính cách | `Template("___")` |
| 11 | `skip_chat` | Button | Nút skip màn hình chat onboarding | `Template("___")` |
| 12 | `home_with_tutorial` | Screen | Home screen với tutorial overlay | `Template("___")` |

---

## 3. Test Flow Steps

### Happy Path — Guest Login

| Step | Action | BasePage Method | Expected Result |
|------|--------|-----------------|-----------------|
| 1 | Chờ home view load xong | `wait_for(home_view, timeout=20)` | `home_view` xuất hiện |
| 2 | Sleep 3s để animation hoàn tất | `self.sleep(3, reason="Wait for home animation")` | App ổn định |
| 3 | Kiểm tra các elements của splash đều có mặt | `check_multiple_elements(tabtostart_button, nem_recall_text, character_game_1)` | Trả về `(pos, True)` |
| 4 | Tap vào Tap To Start | `wait_and_click(tabtostart_button, msg="Tap To Start")` | Chuyển sang màn login options |
| 5 | Nếu Age Panel xuất hiện, agree và continue | `if is_visible(age_panel): wait_and_click(agree_button); wait_and_click(continue_button)` | Pan ẩn, tiếp tục flow |
| 6 | Tap Guest button | `wait_and_click(guest_button, msg="Guest Login")` | Modal xác nhận xuất hiện |
| 7 | Confirm tiếp tục dưới dạng Guest | `wait_for(guest_continue_confirm); wait_and_click(guest_button)` | Bắt đầu onboarding |
| 8 | Sleep 1s | `self.sleep(1, reason="Guest confirm delay")` | — |
| 9 | Skip bài test tính cách | `wait_and_click(skip_personal_test, msg="Skip Personal Test")` | Chuyển sang màn chat |
| 10 | Sleep 2s | `self.sleep(2, reason="Post skip delay")` | — |
| 11 | Skip màn hình chat | `wait_and_click(skip_chat, msg="Skip Chat")` | Về Home |
| 12 | Sleep 3s để home load | `self.sleep(3, reason="Home stabilize")` | — |
| 13 | Assert Home screen visible | `assert_exists(home_with_tutorial, msg="Home with tutorial")` | Home screen hiển thị |
| 14 | Chụp ảnh xác nhận | `take_snapshot(msg="Guest login successfully", filename="home_tutorial.png")` | Screenshot lưu vào report |

### Edge Case — Age Panel không xuất hiện

| Step | Action | ExpectedResult |
|------|--------|----------------|
| A | `is_visible(age_panel)` trả về `False` | Bỏ qua step agree/continue, tiếp tục flow bình thường |
| B | Flow tiếp tục từ Step 6 | Không bị lỗi |

---

## 4. Verification Points

- [ ] `home_with_tutorial` xuất hiện sau khi hoàn thành flow.
- [ ] Không có error dialog, crash, hoặc timeout trong suốt flow.
- [ ] Screenshot lưu trong report với tên `home_tutorial.png`.

---

## 5. Code Hints

```
# Page: LoginPage(BasePage)

def login(self):
    self._wait_for_home_view()   # sleep + wait_for(home_view)
    self._tap_to_start()          # check_multiple_elements + wait_and_click
    self._handle_age_panel()      # if is_visible(age_panel): ...
    self._login_as_guest()        # wait_and_click(guest_button) x2
    self._skip_onboarding()       # wait_and_click(skip_personal_test, skip_chat)
    self._verify_home()           # assert_exists + take_snapshot
```

---

## 6. Files cần tạo

| File | Path |
|------|------|
| Page Object | `core/pages/loginpage.py` |
| Test File | `core/tests/test_login.py` |

---

## 7. Checklist Tester

- [x] Flow đã được verify xem lại
- [ ] Đã cap màn hình mỗi element
- [ ] Đã thay `Template("___")` bằng path ảnh thực
- [ ] Đã test chạy thử 1 lần thủ công trước khi gen code
