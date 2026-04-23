# SPEC FLOW: Email/Password Login

**Feature:** Người dùng đăng nhập bằng tài khoản Email + Mật khẩu  
**Screen(s):** SplashScreen → AgePanelScreen → LoginDialogScreen → HomeScreen  
**Author:** *[tester name]*  
**Date:** 2026-04-20  
**Version:** `1.0`

> 📌 **Trạng thái:** `Verify` — Chờ tester verify flow trước khi gen code.

---

## 1. Preconditions

- App đã cài đặt trên thiết bị Android và kết nối ADB.
- Tài khoản email hợp lệ đã được đăng ký sẵn (dùng cho Happy Path).
- App khởi động từ đầu (cold start, chưa đăng nhập).
- Thiết bị URI đã được cấu hình trong `ide/config.json`.

---

## 2. UI Elements Map

> Tester: sau khi cap màn hình, thay `Template("___")` bằng path ảnh thực tế.

| # | Element Name | Type | Description | Template Path |
|---|--------------|------|-------------|---------------|
| 1 | `splash_screen` | Screen | Màn hình Splash — NEM Recall logo + nhân vật game | `Template("___")` |
| 2 | `btn_tap_to_start` | Button | Nút "Tap to Start" ở cuối màn hình splash (chữ in nghiêng, nền tối) | `Template("___")` |
| 3 | `panel_age_verification` | Panel | Dialog xác nhận tuổi — tiêu đề "Age verification, Privacy Policy & Term of Service" | `Template("___")` |
| 4 | `chk_i_agree` | Checkbox | Checkbox "I Agree" bên trong age panel (ô vuông trống) | `Template("___")` |
| 5 | `btn_age_continue` | Button | Nút "Continue" bên dưới checkbox (màu xám / xanh sau khi tick) | `Template("___")` |
| 6 | `lnk_age_exit` | Link | Link "Exit" dưới nút Continue trong age panel | `Template("___")` |
| 7 | `dialog_login` | Dialog | Toàn bộ dialog Login xuất hiện sau age panel | `Template("___")` |
| 8 | `field_email` | Input | Ô nhập email — placeholder "ex: NEM@example.com", có icon email bên trái | `Template("___")` |
| 9 | `field_password` | Input | Ô nhập mật khẩu — placeholder "Please enter 8-16 characters", có icon eye bên phải | `Template("___")` |
| 10 | `btn_login` | Button | Nút "Login" màu xanh dương, full-width | `Template("___")` |
| 11 | `btn_google_signin` | Button | Nút "Sign in with Google" — logo Google, nền trắng | `Template("___")` |
| 12 | `btn_continue_as_guest` | Button | Nút "Continue as Guest" — nền trắng, viền nhẹ | `Template("___")` |
| 13 | `lnk_register` | Link | Link "Register" góc dưới trái của dialog | `Template("___")` |
| 14 | `lnk_forgot_password` | Link | Link "Forgot Password?" góc dưới phải của dialog | `Template("___")` |
| 15 | `btn_close_login` | Button | Nút "X" góc trên phải của dialog Login | `Template("___")` |
| 16 | `home_screen` | Screen | Màn hình chính sau khi đăng nhập thành công | `Template("___")` |
| 17 | `lbl_login_error` | Label/Toast | Thông báo lỗi khi sai email/mật khẩu (toast hoặc text đỏ) | `Template("___")` |

---

## 3. Test Flow Steps

### Happy Path — Đăng nhập Email thành công

| Step | Action | BasePage Method | Expected Result |
|------|--------|-----------------|-----------------|
| 1 | Chờ màn hình Splash load xong | `wait_for(splash_screen, timeout=20)` | Splash screen và logo NEM Recall hiển thị |
| 2 | Sleep 2s để animation ổn định | `self.sleep(2, reason="Splash animation")` | — |
| 3 | Tap nút "Tap to Start" | `wait_and_click(btn_tap_to_start, msg="Tap to Start")` | Age Verification Panel xuất hiện |
| 4 | Xác nhận Age Panel đang hiển thị | `assert_exists(panel_age_verification, msg="Age Panel")` | Dialog age visible |
| 5 | Tick checkbox "I Agree" | `wait_and_click(chk_i_agree, msg="I Agree checkbox")` | Checkbox được tick, nút Continue active |
| 6 | Sleep 0.5s | `self.sleep(0.5, reason="Checkbox animation")` | — |
| 7 | Tap "Continue" | `wait_and_click(btn_age_continue, msg="Age Continue")` | Age panel ẩn, Login dialog xuất hiện |
| 8 | Xác nhận Login Dialog hiển thị | `assert_exists(dialog_login, msg="Login dialog")` | Dialog login visible |
| 9 | Nhập email vào field email | `clear_and_input(field_email, "user@example.com", msg="Email field")` | Email text hiển thị trong field |
| 10 | Nhập mật khẩu | `clear_and_input(field_password, "password123", msg="Password field")` | Mật khẩu được nhập (hiện dấu •••) |
| 11 | Tap nút "Login" | `wait_and_click(btn_login, msg="Login button")` | Loading / chuyển màn hình |
| 12 | Sleep 3s để home load | `self.sleep(3, reason="Home screen loading")` | — |
| 13 | Assert màn hình Home visible | `assert_exists(home_screen, msg="Home screen")` | Home screen hiển thị → đăng nhập thành công |
| 14 | Chụp ảnh xác nhận | `take_snapshot(msg="Email login successfully", filename="home_after_login.png")` | Screenshot lưu vào report |

---

### Error Path 1 — Sai mật khẩu

| Step | Action | BasePage Method | Expected Result |
|------|--------|-----------------|-----------------|
| 1–8 | (Giống Happy Path step 1–8) | — | Login dialog hiển thị |
| 9 | Nhập email hợp lệ | `clear_and_input(field_email, "user@example.com", msg="Email field")` | Email nhập vào |
| 10 | Nhập mật khẩu SAI | `clear_and_input(field_password, "wrongpass", msg="Password field")` | Mật khẩu nhập vào |
| 11 | Tap nút "Login" | `wait_and_click(btn_login, msg="Login button")` | Hiển thị thông báo lỗi |
| 12 | Assert thông báo lỗi xuất hiện | `assert_exists(lbl_login_error, msg="Login error notification")` | Toast/text lỗi visible |
| 13 | Assert không chuyển sang Home | `assert_not_exists(home_screen, msg="Should NOT be on home screen")` | Vẫn ở màn Login |
| 14 | Chụp ảnh lỗi | `take_snapshot(msg="Login failed - wrong password", filename="login_error.png")` | Screenshot lưu |

---

### Error Path 2 — Bỏ trống email hoặc mật khẩu

| Step | Action | BasePage Method | Expected Result |
|------|--------|-----------------|-----------------|
| 1–8 | (Giống Happy Path step 1–8) | — | Login dialog hiển thị |
| 9 | Không nhập gì, tap "Login" ngay | `wait_and_click(btn_login, msg="Login button empty")` | Thông báo validate lỗi |
| 10 | Assert lỗi validation xuất hiện | `assert_exists(lbl_login_error, msg="Empty field error")` | Lỗi "required field" visible |
| 11 | Assert vẫn ở màn Login | `assert_not_exists(home_screen, msg="Should still be on login")` | Không chuyển sang Home |

---

### Edge Case — Age Panel không xuất hiện

| Step | Action | Expected Result |
|------|--------|-----------------|
| A | Sau khi tap "Tap to Start", `is_visible(panel_age_verification)` = False | Bỏ qua step 4–7, Login dialog xuất hiện trực tiếp |
| B | Flow tiếp tục từ Step 8 | Không bị lỗi, đăng nhập bình thường |

---

## 4. Verification Points

- [ ] Sau khi đăng nhập thành công: `home_screen` hiển thị.
- [ ] Không có error dialog, crash, hoặc timeout trong Happy Path.
- [ ] Khi sai mật khẩu: `lbl_login_error` xuất hiện, `home_screen` không xuất hiện.
- [ ] Khi bỏ trống: validation lỗi hiển thị ngay lập tức.
- [ ] Screenshot `home_after_login.png` tồn tại trong report.

---

## 5. Code Hints

```
# Page: EmailLoginPage(BasePage)

def login(self, email: str, password: str):
    self._wait_for_splash()            # sleep + wait_for(splash_screen)
    self._tap_to_start()               # wait_and_click(btn_tap_to_start)
    self._handle_age_panel()           # if is_visible(panel_age_verification): ...
    self._fill_and_submit(email, password)  # clear_and_input x2 + wait_and_click(btn_login)
    self._verify_home()                # assert_exists(home_screen) + take_snapshot

def _handle_age_panel(self):
    if self.is_visible(panel_age_verification):
        self.wait_and_click(chk_i_agree, msg="I Agree")
        self.sleep(0.5, reason="Checkbox animation")
        self.wait_and_click(btn_age_continue, msg="Age Continue")

def _fill_and_submit(self, email, password):
    self.assert_exists(dialog_login, msg="Login dialog visible")
    self.clear_and_input(field_email, email, msg="Email")
    self.clear_and_input(field_password, password, msg="Password")
    self.wait_and_click(btn_login, msg="Login button")
```

---

## 6. Files cần tạo

| File | Path |
|------|------|
| Page Object | `core/pages/emailloginpage.py` |
| Test File | `core/tests/test_email_login.py` |

---

## 7. Checklist Tester

- [ ] Đã đọc lại toàn bộ flow và xác nhận đúng
- [ ] Đã xác nhận tên tất cả 17 UI Elements
- [ ] Đã cap màn hình: **SplashScreen**
- [ ] Đã cap màn hình: **Age Verification Panel** (cả state trước/sau khi tick I Agree)
- [ ] Đã cap màn hình: **Login Dialog** (email field, password field, login button)
- [ ] Đã cap màn hình: **Home Screen** (sau login thành công)
- [ ] Đã cap màn hình: **Error state** (toast lỗi khi sai mật khẩu)
- [ ] Đã thay tất cả `Template("___")` bằng path ảnh thực
- [ ] Đổi trạng thái từ `DRAFT` → `VERIFIED`
- [ ] Sẵn sàng đưa file này vào chat để gen code
