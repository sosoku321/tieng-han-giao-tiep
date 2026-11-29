# QUY TẮC XUẤT FILE POWERPOINT (.PPTX) – PHONG CÁCH TỰ NHIÊN, GẦN GŨI

Khi được yêu cầu tạo file `.pptx` từ bất kỳ file `slides_md/slide_XX_*.md` nào trong dự án, bắt buộc tuân thủ nghiêm ngặt các quy định thẩm mỹ sau để slide trông tự nhiên như giáo viên tự soạn, tuyệt đối tránh cảm giác rập khuôn công nghệ của AI:

## 1. Cấu trúc thư mục & Công cụ
- Sử dụng thư viện `python-pptx`.
- Xuất file `.pptx` vào thư mục `output_pptx/` và lưu script Python vào thư mục `scripts/`.

## 2. Kích thước & Triết lý Bố cục (Thoáng – Sạch – Không đóng khung thừa)
- **Tỷ lệ khung hình:** Widescreen 16:9 (`width = Inches(13.333)`, `height = Inches(7.5)`).
- **Lề rộng thoáng mắt:** Cách mép trái/phải `0.8 inches`, cách mép trên/dưới `0.6 inches`.
- **CẤM lạm dụng khung thẻ (Card/Box):**
  - KHÔNG vẽ khung viền hay đổ bóng bao quanh từng gạch đầu dòng. Hãy đặt văn bản trực tiếp lên nền slide như một trang giáo án/bảng viết sạch sẽ.
  - Chỉ được dùng tối đa **1 khối nền màu nhạt (không viền)** trên một slide cho các phần đặc biệt như *Đoạn hội thoại* hoặc *Mẹo ghi nhớ*.
- **KHÔNG chèn khung hình ảnh (Image Placeholder):** Tuyệt đối không tạo ô trống hay khung chờ chèn hình ảnh minh họa; trình bày toàn bộ nội dung bằng chữ cỡ lớn, bảng biểu và các hình khối cơ bản (mũi tên, ô vuông) của PowerPoint.
- **Tự động xuống dòng:** Bắt buộc bật `word_wrap = True` cho tất cả khung chữ và ô trong bảng.

## 3. Bảng màu Ấm áp – Dịu mắt khi chiếu TV (Tránh màu xanh AI)
- **Nền slide nội dung:** Trắng kem giấy sách (`#FAF8F5`) — tạo cảm giác ấm áp, gần gũi, chống chói mắt cho học viên lớn tuổi.
- **Nền trang bìa & trang chuyển buổi:** Xanh cổ vịt trầm / Xanh bảng học (`#2B5B6C`), chữ trắng kem (`#FAF8F5`) kèm 1 dải màu vàng đất ấm (`#E09F3E`) làm điểm nhấn nhẹ.
- **Màu chữ chính:** Xám than chì đậm (`#2D3142`) thay vì đen tuyền `#000000` để chữ mềm mại hơn.
- **Màu nhấn 1 (Chữ tiếng Hàn & Công thức):** Xanh cổ vịt đậm (`#1F4E5F`).
- **Màu nhấn 2 (Lưu ý phát âm / Bất quy tắc / Điểm cấm kỵ):** Đỏ gạch ấm (`#C84B31`).
- **Màu nền hộp Mẹo nhớ / Hội thoại:** Vàng kem nhạt (`#F4EFE6`) hoặc Xanh bạc hà rất nhạt (`#EAF2F4`), **không kẻ viền đậm**.

## 4. Quy chuẩn Font & Cỡ chữ (Dễ đọc cho mọi độ tuổi)
- **Tách riêng Font theo ngôn ngữ (Bắt buộc để tiếng Việt rõ nét, không bị mảnh):**
  - **Tiếng Việt & số/ký hiệu Latin:** Dùng **`Arial`** (`run.font.name = "Arial"`).
  - **Tiếng Hàn (Hangeul):** Dùng **`Malgun Gothic`** (thiết lập qua thuộc tính East Asian font `a:ea` trong XML của `python-pptx` hoặc tách `run` riêng cho chữ Hàn).
- **Cỡ chữ tối thiểu:**
  - **Trang bìa:** Tiêu đề chính `36pt – 40pt` (In đậm), nội dung buổi học `20pt`.
  - **Tiêu đề Slide (Header):** `26pt` (In đậm), căn trái, phía dưới chỉ có 1 đường kẻ ngang mảnh màu `#D6CFC7` (không vẽ banner hộp chữ nhật nặng nề).
  - **Từ vựng / Chữ Hàn trọng tâm:** `26pt – 34pt` (In đậm). Riêng slide dạy mặt chữ cái Hangeul đơn lẻ để cỡ `42pt – 48pt`.
  - **Nội dung chính / Ví dụ:** `19pt – 22pt`, giãn dòng `1.3` (`line_spacing = 1.3`).
  - **Bảng biểu (Table):** Tối giản đường kẻ (chỉ dùng đường kẻ ngang mảnh `#DCD6CE`, bỏ kẻ dọc), tiêu đề cột nền `#E6E0D6` chữ `19pt` in đậm, nội dung ô nền trắng kem chữ `18pt`.

## 5. Xử lý "Ghi chú giảng viên" (Speaker Notes)
- **TUYỆT ĐỐI KHÔNG** đưa nội dung sau `- **Ghi chú giảng viên:**` lên mặt slide chiếu TV.
- Chuyển toàn bộ phần ghi chú này vào **Speaker Notes** của slide tương ứng (`slide.notes_slide.notes_text_frame.text`).

## 6. Kiểm tra đầu ra
- Sau khi chạy script, kiểm tra số lượng slide tạo ra khớp với số `### Slide X:` trong file `.md` và thông báo đường dẫn file `.pptx`.

## 7. Quy tắc Bảo vệ Chỉnh sửa Thủ công (Chống ghi đè)
- Trước khi xuất file `.pptx`, luôn kiểm tra xem file đó đã tồn tại trong `output_pptx/` hay chưa.
- **Nếu file `.pptx` CHƯA tồn tại:** Chạy script `scripts/build_XX_*.py` để tạo mới từ file Markdown.
- **Nếu file `.pptx` ĐÃ tồn tại:** **TUYỆT ĐỐI KHÔNG** chạy lại `build_XX_*.py` để ghi đè toàn bộ file. Phải viết một script chỉnh sửa riêng mở trực tiếp file `.pptx` hiện có (`prs = Presentation("output_pptx/...")`), chỉ thêm/sửa đúng slide hoặc đoạn chữ được yêu cầu và giữ nguyên 100% định dạng các slide khác mà người dùng đã chỉnh tay.