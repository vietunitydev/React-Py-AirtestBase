# Setup Instructions cho Môi Trường Phát Triển & Deploy

Dưới đây là checklist các thao tác bắt buộc để một người mới / môi trường mới có thể checkout code và chạy dự án này trơn tru.

---

## 1. Yêu cầu Hệ thống cơ bản (Prerequisites)

- **Hệ điều hành**: macOS / Linux / Windows
- **Python**: Phiên bản 3.9 trở lên
- **Node.js**: Phiên bản 18 LTS hoặc 20 LTS (Quản lý qua `nvm` - Node Version Manager được khuyên dùng)
- **ADB Command Line**: Nằm trong package Android SDK Platform-Tools hoặc bộ công cụ Airtest. Path của `adb` CẦN được cấu hình trong biến môi trường hệ thống (`$PATH`).

---

## 2. Thiết lập Môi trường Python (Core)

Mọi code logic test đều là Python.

**Cách thiết lập môi trường ảo (Virtualenv):**
1. Mở Desktop/Terminal tại thư mục root dự án (`AirtestBase/`).
2. Khởi tạo môi trường ảo (Tuỳ chọn nhưng cực kỳ khuyên dùng):
   ```bash
   python -m venv venv
   ```
3. Kích hoạt venv (Với macOS/Linux):
   ```bash
   source venv/bin/activate
   ```
   (Với Windows):
   ```cmd
   .\venv\Scripts\activate
   ```
4. Cài đặt các thư viện lõi của Airtest Automation:
   ```bash
   pip install -r requirement.txt
   ```
   *(Trường hợp bạn gặp lỗi version, hãy chạy thủ công `pip install airtest pocoui`)*.

---

## 3. Thiết lập ws-scrcpy cho IDE Web (Mirroring màn hình)

Do phần IDE phụ thuộc vào `ws-scrcpy` để stream giao diện Android vào WebView, dự án hiện phải liên kết với nó ở local port 8000.

1. Bạn cần chuẩn bị repo bên thứ 3:
   ```bash
   # Di chuyển ra ngoài project hoặc đặt cùng cấp tuỳ ý
   cd ~
   git clone https://github.com/NetrisTV/ws-scrcpy.git
   cd ws-scrcpy
   ```
2. Cài gói và khởi chạy độc lập:
   ```bash
   npm install
   npm start
   ```
   *(Log thông báo `Server listening on 8000` tức là hệ thống share màn hình đã sẵn sàng)*.

---

## 4. Thiết lập IDE Server Frontend - Backend

Với các module React và Express IDE trong dự án của chúng ta:

**Cài đặt các Modules IDE:**
1. Cài đặt Backend:
   ```bash
   cd AirtestBase/ide/server
   npm install
   ```
2. Cài đặt Frontend:
   ```bash
   cd AirtestBase/ide/client
   npm install
   ```

*(Nếu gặp lỗi tương thích các NPM package trên các phiên bản Node cũ, bạn có thể chạy `npm install --legacy-peer-deps`)*.

---

## 5. Các bước Start-up hàng ngày (Chạy Daily)

Bất kỳ khi nào làm việc, cần bật đồng thời 3 terminal (Nếu chỉ viết code IDE).
*Nếu bạn chỉ muốn chạy Airtest automation, chỉ cần làm bước **Terminal 1**.*

**Terminal 1:** (Stream Màn Hình Android ra Cổng 8000)
```bash
cd [Đường_dẫn_workspace]/ws-scrcpy
npm start
```

**Terminal 2:** (Khởi chạy IDE API/Socket Backend Cổng 3001)
```bash
cd AirtestBase/ide/server
npm start
```

**Terminal 3:** (Khởi chạy React Webpack Dev Server IDE Cổng 5173)
```bash
cd AirtestBase/ide/client
npm run dev
```

Sau khi Terminal 3 khởi động hoàn tất, truy cập URL in trên console (VD `http://localhost:5173`) vào trình duyệt Chrome.

---

## Q/A - Troubleshoot

**Q: Giao diện IDE (Cột DeviceView số 3) chạy được, nhưng màn hình bị trắng bóc/báo lỗi websocket trên terminal IDE server?**
**A**:
1. Chắc chắn rằng điện thoại đã cấp quyền cho ADB. Chạy `adb devices`, thiết bị phải báo đang ở trạng thái `device` (Không phải `unauthorized`).
2. Server ws-scrcpy (bước 3) chưa được bật hoặc chạy sai port. Default port mapping yêu cầu là 8000.

**Q: IDE Editor load file lỗi (Panel vị trí giữa)?**
**A**: Server ADB API (Bước 4 - ide/server) tại port 3001 chưa được start lên.
