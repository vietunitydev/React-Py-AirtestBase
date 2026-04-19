# Open Spec Template — AI Spec Flow Generator

> **Mục đích của file này:**  
> Đây là **base template** mà AI sử dụng để sinh ra một *Spec Flow File* (`specs/<feature>_spec.md`)  
> từ mô tả tính năng + ảnh design mà tester cung cấp.
>
> **Quy trình đầy đủ:**
> ```
> [Tester] Mô tả tính năng + ảnh design
>       ↓  (AI đọc template này)
> [AI]    Sinh ra specs/<feature>_spec.md
>       ↓  (Tester verify flow)
> [Tester] Đưa spec vào chat
>       ↓
> [AI]    Sinh ra pages/<feature>page.py + tests/test_<feature>.py
>       ↓
> [Tester] Chạy cap màn hình, thay ảnh vào Template("___")
> ```

---

## ⚠️ Hướng dẫn cho AI khi sinh Spec Flow

Khi tester cung cấp mô tả + ảnh, AI phải điền đầy đủ vào các section dưới:

1. Thay thế mọi dòng in nghiêng `*...*` bằng nội dung thực tế.
2. Liệt kê đủ **tất cả** UI elements (button, label, field, panel) trong ảnh.
3. Mỗi Step phải ghi rõ **Action** (hàm BasePage nào) + **Expected Result**.
4. Section `[CODE HINTS]` gợi ý hàm BasePage phù hợp — **không viết code đầy đủ** ở đây.
5. Template image paths sẽ là `Template("___")` — tester sẽ thay sau khi cap màn hình.

---

# SPEC FLOW: *[Tên tính năng]*

**Feature:** *Mô tả ngắn gọn tính năng (VD: User Login via Guest Account)*  
**Screen(s):** *Tên màn hình liên quan (VD: SplashScreen → LoginScreen → HomeScreen)*  
**Author:** *Tên tester*  
**Date:** *YYYY-MM-DD*  
**Version:** `1.0`

---

## 1. Preconditions (Điều kiện tiên quyết)

- *VD: App đã được cài đặt trên thiết bị.*
- *VD: Thiết bị kết nối ADB.*
- *VD: Chưa đăng nhập (fresh state).*

---

## 2. UI Elements Map (Bản đồ phần tử UI)

> AI điền từ ảnh design. Tester sau đó thêm path ảnh thực khi cap màn hình.

| # | Element Name | Type | Description | Template Path |
|---|--------------|------|-------------|---------------|
| 1 | `*btn_submit*` | Button | *VD: Nút "Đăng nhập" màu xanh* | `Template("___")` |
| 2 | `*lbl_title*` | Label/Text | *VD: Tiêu đề màn hình* | `Template("___")` |
| 3 | `*field_username*` | Input | *VD: Ô nhập username* | `Template("___")` |
| 4 | `*panel_error*` | Panel | *VD: Thông báo lỗi khi sai mật khẩu* | `Template("___")` |
| ... | ... | ... | ... | `Template("___")` |

---

## 3. Test Flow Steps

### Happy Path (Luồng thành công)

| Step | Action | BasePage Method | Expected Result |
|------|--------|-----------------|-----------------|
| 1 | *Khởi động app, chờ màn hình load* | `wait_for(lbl_title)` | *Màn hình hiển thị tiêu đề* |
| 2 | *Nhập username* | `clear_and_input(field_username, "user@example.com")` | *Text hiển thị trong field* |
| 3 | *Nhấn nút Submit* | `wait_and_click(btn_submit)` | *Màn hình chuyển sang Home* |
| 4 | *Xác minh chuyển màn hình thành công* | `assert_exists(lbl_home_title)` | *Home title xuất hiện* |
| 5 | *Chụp ảnh xác nhận* | `take_snapshot(msg="Login success")` | *Screenshot lưu vào report* |

### Error Path (Luồng lỗi / Edge case)

| Step | Action | BasePage Method | Expected Result |
|------|--------|-----------------|-----------------|
| 1 | *Nhập sai mật khẩu* | `clear_and_input(field_password, "wrong")` | *Text nhập vào field* |
| 2 | *Nhấn Submit* | `wait_and_click(btn_submit)` | *Thông báo lỗi xuất hiện* |
| 3 | *Xác minh lỗi hiển thị* | `assert_exists(panel_error, msg="Error panel")` | *Panel lỗi visible* |
| 4 | *Xác minh không chuyển màn hình* | `assert_not_exists(lbl_home_title)` | *Vẫn ở màn login* |

---

## 4. Verification Points (Điểm kiểm tra)

> Liệt kê các điều kiện phải đúng sau khi flow hoàn thành.

- [ ] *VD: Người dùng đã đăng nhập thành công và thấy màn hình Home.*
- [ ] *VD: Không có thông báo lỗi xuất hiện.*
- [ ] *VD: Screenshot cuối cùng chứa icon avatar của user.*

---

## 5. Code Hints (Gợi ý code — không phải code hoàn chỉnh)

```
# Page Object sẽ cần:
class *FeatureName*Page(BasePage):

    # Step 1 — Wait for screen
    wait_for(lbl_title, msg="Screen title")

    # Step 2 — Input data
    clear_and_input(field_username, text_content, msg="Username field")

    # Step 3 — Submit
    wait_and_click(btn_submit, msg="Submit button")

    # Step 4 — Verify success
    assert_exists(lbl_home_title, msg="Home title")

    # Step 5 — Snapshot
    take_snapshot(msg="[PASS] Login success", filename="login_success.png")
```

---

## 6. Page File & Test File cần tạo

> AI sẽ tạo 2 files sau dựa trên spec này:

| File | Path | Mô tả |
|------|------|--------|
| Page Object | `core/pages/*feature*page.py` | Chứa class `*Feature*Page(BasePage)` với các method step |
| Test File | `core/tests/test_*feature*.py` | Chứa `run_test()` gọi page object |

---

## 7. Checklist cho Tester trước khi đưa spec vào AI để gen code

- [ ] Đã verify đúng tên tất cả UI Elements
- [ ] Đã xác nhận thứ tự Steps là đúng
- [ ] Đã cap màn hình và có đủ ảnh cho mỗi Template
- [ ] Đã thay `Template("___")` bằng path ảnh thực
- [ ] Đã xác nhận Preconditions
- [ ] Đã thêm Error Path nếu cần
