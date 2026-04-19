# 🚀 AI Test Case Auto-Generation Workflow

Quy trình này cho phép tester **tự động sinh ra test case** từ mô tả tính năng + ảnh design,  
chỉ cần thay thế ảnh thực tế vào sau khi gen.

---

## Tổng quan quy trình

```
┌─────────────────────────────────────────────────────────────┐
│  BƯỚC 1 — Tester cung cấp đầu vào                          │
│  • Mô tả tính năng bằng văn bản                             │
│  • Ảnh design / screenshot của màn hình                     │
└─────────────────────┬───────────────────────────────────────┘
                      │ (đưa vào chat với AI)
                      ▼
┌─────────────────────────────────────────────────────────────┐
│  BƯỚC 2 — AI sinh Spec Flow File                            │
│  AI đọc OPEN_SPEC_TEMPLATE.md và gen ra:                    │
│  → specs/<feature>_spec.md                                  │
└─────────────────────┬───────────────────────────────────────┘
                      │ (tester verify)
                      ▼
┌─────────────────────────────────────────────────────────────┐
│  BƯỚC 3 — Tester verify Spec File                           │
│  • Đọc file .md vừa gen                                     │
│  • Check UI Elements đủ chưa                                │
│  • Check thứ tự Steps đúng chưa                             │
│  • Tick checklist cuối file                                 │
│  • Đưa file .md vào chat tiếp theo                          │
└─────────────────────┬───────────────────────────────────────┘
                      │ (đưa spec vào chat với AI)
                      ▼
┌─────────────────────────────────────────────────────────────┐
│  BƯỚC 4 — AI sinh Code Files                                │
│  AI đọc spec và gen ra 2 files:                             │
│  → core/pages/<feature>page.py  (Page Object)              │
│  → core/tests/test_<feature>.py (Test Script)              │
│                                                             │
│  Tất cả images dùng Template("___") với comment mô tả      │
└─────────────────────┬───────────────────────────────────────┘
                      │ (tester cap màn hình)
                      ▼
┌─────────────────────────────────────────────────────────────┐
│  BƯỚC 5 — Tester thay Template("___") bằng ảnh thực        │
│  • Sử dụng tính năng "Cap màn hình" trong IDE               │
│  • Airtest IDE tự gen path ảnh (Template("core/..."))       │
│  • Thay từng Template("___") bằng path thực tế              │
└─────────────────────┬───────────────────────────────────────┘
                      │ (chạy test)
                      ▼
┌─────────────────────────────────────────────────────────────┐
│  BƯỚC 6 — Chạy & Verify                                     │
│  python core/tests/test_<feature>.py                        │
│  Xem HTML report trong core/reports/                        │
└─────────────────────────────────────────────────────────────┘
```

---

## 📁 Cấu trúc thư mục `specs/`

```
specs/
├── WORKFLOW.md               ← File này — hướng dẫn quy trình
├── BASEPAGE_API.md           ← Tài liệu tất cả hàm trong BasePage
├── OPEN_SPEC_TEMPLATE.md     ← Template gốc AI dùng để gen spec
└── examples/
    ├── login_spec.md             ← Ví dụ spec đã gen (Login feature)
    └── loginpage_generated.py    ← Ví dụ page code đã gen (với Template("___"))
```

---

## 📝 Prompt mẫu cho AI — Bước 2 (Gen Spec)

> Copy đoạn này vào chat, thay phần trong `[]`:

```
Hãy đọc file `specs/OPEN_SPEC_TEMPLATE.md` và `specs/BASEPAGE_API.md`,
sau đó gen ra file spec flow cho tính năng sau:

**Tên tính năng:** [VD: Profile Settings]
**Mô tả:** [VD: User chỉnh sửa tên và avatar trong trang Profile Settings]
**Màn hình liên quan:** [VD: HomeScreen → ProfileScreen → EditProfileScreen]

Ảnh design đính kèm: [đính kèm ảnh]

Sinh ra file: specs/profile_settings_spec.md
```

---

## 📝 Prompt mẫu cho AI — Bước 4 (Gen Code)

> Copy đoạn này vào chat kèm file spec:

```
Tôi đã verify spec flow sau: [đính kèm / dán nội dung specs/profile_settings_spec.md]

Hãy đọc `specs/BASEPAGE_API.md` và gen ra 2 files:
1. core/pages/profilesettingspage.py
2. core/tests/test_profile_settings.py

Yêu cầu:
- Dùng Template("___") cho tất cả images, có comment mô tả element
- Tuân theo pattern của file core/pages/loginpage.py
- Tuân theo pattern của file core/tests/test_login.py
- Dùng đúng các hàm từ BasePage (không gọi airtest API trực tiếp)
```

---

## ⚡ Quy tắc khi viết Page Object

1. **Kế thừa BasePage** — `class MyPage(BasePage): super().__init__()`
2. **Dùng hàm BasePage** — không gọi `touch()`, `wait()`, `exists()` trực tiếp
3. **Tách bước nhỏ** — mỗi `_private_method` = 1 step trong spec
4. **Template("___")** — mọi ảnh đều placeholder cho đến khi tester capped
5. **Comment mô tả** — mỗi Template đều có `# TODO: cap <element name>`
6. **Timing constants** — định nghĩa `DELAY_SECONDS` ở class level, không dùng magic number

---

## 🔑 Quy tắc đặt tên

| Thành phần | Convention | Ví dụ |
|-----------|------------|-------|
| Page class | `PascalCase` + `Page` | `ProfileSettingsPage` |
| Page file | `snake_case` + `page.py` | `profilesettingspage.py` |
| Test file | `test_` + `snake_case.py` | `test_profile_settings.py` |
| Template var | `snake_case` (noun) | `btn_save_profile`, `lbl_error` |
| Method (public) | `snake_case` (action) | `edit_profile()`, `save_changes()` |
| Method (private step) | `_snake_case` | `_fill_name_field()` |
| Delay constant | `UPPER_SNAKE_CASE` + `_SECONDS` | `AFTER_SAVE_DELAY_SECONDS` |

---

## 📸 Hướng dẫn Cap màn hình với Airtest IDE

1. Mở IDE tại `http://localhost:3000`
2. Kết nối thiết bị và mở app
3. Điều hướng đến màn hình cần cap
4. Click **"Snapshot"** → chọn vùng element
5. Airtest IDE tự gen `Template("core/pages/images/tplXXXXXXXXXXXXX.png")`
6. Copy path đó, thay vào `Template("___")` tương ứng trong page file
