# Hướng dẫn cài đặt Google Sheet làm Database (Miễn phí)

## Bước 1: Tạo Google Sheet
1. Truy cập Google Drive và tạo một file **Google Sheet** mới (đặt tên ví dụ: `Quan_ly_So_cap_1`).
2. Trên thanh menu, chọn **Tiện ích mở rộng (Extensions) → Apps Script**.

## Bước 2: Dán mã Backend
1. Xóa hết code mặc định trong file `Code.gs` của Apps Script.
2. Copy toàn bộ nội dung file `backend/Code.gs` trong dự án này và dán vào.
3. Chỉnh 2 dòng ở đầu file (nếu cần):
   - `VALID_CLASS_CODES`: Danh sách mã lớp dùng để học viên **Đăng ký** (mặc định: `['SOCAP1', 'SOCAP1_K2']`).
   - `GEMINI_API_KEY`: (Tùy chọn) Lấy key miễn phí tại [Google AI Studio](https://aistudio.google.com/) và dán vào giữa cặp dấu nháy `''` để bật chế độ Chatbot AI tự do.
4. Bấm **Lưu (Ctrl + S)**.

## Bước 3: Triển khai thành Web App
1. Bấm nút **Triển khai (Deploy) → Tùy chọn triển khai mới (New deployment)**.
2. Ở mục **Chọn loại (Select type)**, chọn biểu tượng bánh răng → **Ứng dụng web (Web app)**.
3. Thiết lập:
   - **Thực thi dưới danh nghĩa (Execute as)**: `Tôi (Me)`
   - **Người có quyền truy cập (Who has access)**: `Bất kỳ ai (Anyone)`
4. Bấm **Triển khai (Deploy)**.
5. Lần đầu Google sẽ hiện cảnh báo *"Ứng dụng chưa được xác minh"* → bấm **Nâng cao (Advanced) → Đi tới ... (không an toàn) → Cho phép (Allow)**.
6. Copy đường link **Web app URL** (dạng `https://script.google.com/macros/s/.../exec`) để dán vào file cấu hình `web/src/config/api.js` (hoặc biến môi trường `VITE_API_URL` khi build).

## Cách quản lý học viên hàng ngày
- Tab **`HocVien`** tự động được tạo:
  - Kết thúc khóa học hoặc có học viên nghỉ: chỉ cần **xóa dòng** của học viên đó (hoặc đổi chữ `Active` thành `Locked`).
- Tab **`LichSuNopBai`** tự động ghi từng lượt nộp bài kiểm tra kèm ngày giờ, điểm số và chi tiết các câu làm sai.
