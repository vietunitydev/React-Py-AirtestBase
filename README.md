# Airtest Automation System with Custom IDE

Hệ thống cung cấp một giải pháp Automation Test trên thiết bị Android bằng Python (dựa trên thư viện Airtest) kết hợp với một React IDE giúp:
1. **Quản lý code base (Core)**: Tổ chức mã nguồn test theo cấu trúc Modular/Page Object Model vững chắc.
2. **IDE Client/Server (IDE)**: View UI thiết bị trực tiếp trên trình duyệt, có hỗ trợ xem log ADB, thao tác touch qua web, và duyệt mã nguồn.

Project này tích hợp cả **Backend Node.js + Frontend React (Vite)** cho phần IDE và **Python 3** cho hệ thống xử lý logic automation.

---

## 🛠 Project Structure

Sau khi cấu trúc lại, thư mục gốc của project gồm:

```
AirtestBase/
├── core/                    # Toàn bộ mã nguồn Python Automation
│   ├── configs/             # Cấu hình thiết bị, global settings
│   ├── pages/               # Page Object Model (BasePage, LoginPage...)
│   ├── runner/              # Các package quản lý test lifecycle (scheduler, worker, reporter...)
│   └── tests/               # Nơi chứa kịch bản (test scripts)
├── ide/                     # Ứng dụng IDE (Web-based)
│   ├── client/              # React (Vite) App: Cung cấp giao diện 3-panel (Tree, Editor, Device)
│   └── server/              # Node.js Express Server: Làm proxy giữa ADB, hệ thống test và React client
├── check_dev.py             # Script quick-check kết nối device
└── runner.py                # Python Script: Entry Point ngắn gọn gọi TestScheduler trong core
```

---

## 🖥 1. Chạy phần IDE (Web-based)

Phần IDE yêu cầu có Node.js (phiên bản khuyến nghị: v18+).

### Bước 1: Chuẩn bị ws-scrcpy
IDE tích hợp hiển thị thiết bị bằng giao thức WebSockets thông qua dự án mã nguồn mở `ws-scrcpy`.
1. Clone dự án `ws-scrcpy` về máy hoặc máy chủ:
   ```bash
   git clone https://github.com/NetrisTV/ws-scrcpy.git
   ```
2. Chuyển vào thư mục và chạy:
   ```bash
   cd ws-scrcpy
   npm install
   npm start
   ```
   *Quá trình này sẽ khởi chạy một server stream màn hình điện thoại (thường ở port 8000).*

### Bước 2: Chạy IDE Server (Node.js)
Máy chủ IDE này đóng vai trò giao tiếp (ADB bridge) và phục vụ API lấy danh sách file cho Editor:
1. Mở Terminal / Command Prompt mới.
2. Đi đến thư mục `ide/server`:
   ```bash
   cd AirtestBase/ide/server
   npm install
   npm start
   ```
   *Server IDE sẽ chạy ở cổng `3001`.*

### Bước 3: Chạy IDE Client (React/Vite)
Giao diện người dùng:
1. Mở Terminal / Command Prompt mới.
2. Đi đến thư mục `ide/client`:
   ```bash
   cd AirtestBase/ide/client
   npm install
   npm run dev
   ```
   *Vite sẽ compile thư mục và cung cấp URL web cục bộ (thường là `http://localhost:5173`). Mở browser truy cập đường link để xem IDE với tính năng touch, duyệt file.*

---

## 🚀 2. Chạy Automation Test (Phần Core Python)

Để bắt đầu chạy Automation (không cần IDE nếu chỉ muốn chạy test thuần trên terminal):

### Bước 1: Cài đặt thư viện Python
Yêu cầu Python 3.
Trong thư mục gốc (`AirtestBase/`), cài đặt môi trường như sau:
```bash
pip install -r requirement.txt
```
*(Hãy đảm bảo file requirements có chứa từ khóa `airtest`, `pocoui` nếu bạn dùng Poco).*

### Bước 2: Định nghĩa thiết bị và thiết lập
1. Mở file `core/configs/settings.py` (hoặc sửa qua Web IDE).
2. Tìm biến `DEVICE_URIS = ["Android://127.0.0.1:5037/DEVICE_SERIAL_CỦA_BAN"]`.
3. Thay chuỗi bôi đậm bằng Device Serial kết nối tới máy.

### Bước 3: Build code/Lên kịch bản
1. **Pages**: Chứa logic nhận diện các Object (Template ảnh, xpath,...), tạo ra tại `core/pages/`.
2. **Scripts**: Gọi logic các pages, tạo file tên dạng `test_ABC.py` trong `core/tests`.
3. Tại `core/configs/settings.py`, thêm tên file test của bạn vào mảng `TEST_SCRIPTS`.

### Bước 4: Chạy toàn bộ Test
Run system Automation Test bằng command:
```bash
cd AirtestBase/
python runner.py
```
> Khi test hoàn thành, hệ thống sẽ tự sinh Error Logs tại thư mục `logs/` và Summary HTML Reports tại thư mục `reports/`.

---

## 📝 Lưu ý hệ thống ADB

*  Đảm bảo quá trình chạy có ADB hoạt động ổn định và máy Android/Emulator bật chế độ `USB Debugging`.
*  Bạn có thể chạy `python check_dev.py` nếu muốn kiểm thử nhanh kết nối ADB Python.
*  Mọi logic core xử lý đã chuẩn hóa và không còn biến toàn cục chéo nhau, bạn chỉ cần phát triển code ở lớp Page Object là hệ thống Worker sẽ tự handle vòng lặp an toàn.
