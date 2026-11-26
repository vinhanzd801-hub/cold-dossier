# THE COLD DOSSIER — CONTENT & DESIGN GUIDELINES

Tài liệu này ghi nhớ toàn bộ các nguyên tắc cốt lõi đã được thống nhất cho hệ thống The Cold Dossier:

## 1. Nguyên Tắc Hình Ảnh (Image Integrity & Authenticity)
- **Không dùng ảnh stock chung chung:** Tuyệt đối không dùng ảnh phong cảnh, rừng cây, bàn phím vu vơ (Unsplash generic).
- **100% Ảnh Tư liệu & Chứng cứ Pháp y Thật:** Sử dụng ảnh tư liệu lịch sử, lệnh truy nã FBI, hồ sơ lưu trữ cảnh sát (SFPD, LAPD, Cook County, Milwaukee, Scotland Yard, SLED...), ảnh hiện trường hoặc vật chứng giám định pháp y thực tế.
- **Không bao giờ trùng lặp ảnh trong cùng một bài viết:** Ảnh banner và tất cả các ảnh minh họa chèn trong nội dung bài viết phải hoàn toàn khác biệt nhau (Zero duplicates).
- **Chú thích rõ ràng kèm nguồn:** Mọi ảnh chèn đều có định dạng chuẩn `![Tên hiện vật/Mô tả hiện trường | Cơ quan lưu trữ/Nguồn](/static/images/cases/...)`.

## 2. Nguyên Tắc Danh Mục & Số Lượng Bài Viết
- Mỗi chuyên mục luôn duy trì **đủ ít nhất 5 bài viết chuyên sâu**:
  1. **Latest News:** Tập trung vào các vụ án có diễn biến mới, phiên tòa đang diễn ra, cập nhật ADN hoặc tình tiết thời sự (2024-2025).
  2. **Classic Cases:** Các kỳ án bí ẩn lịch sử kinh điển chưa có lời giải.
  3. **Most Notorious:** Những kẻ thủ ác, sát nhân hàng loạt khét tiếng nhất lịch sử tội phạm học.
- Mỗi bài viết phải có đầy đủ: Trích dẫn hồ sơ, dòng thời gian ngày giờ chi tiết, 4 vật chứng pháp y phân loại rõ ràng, cuộc thăm dò giả thuyết tương tác cho độc giả.

## 3. Nguyên Tắc Giao Diện & Bố Cục
- **Giới hạn số lượng hiển thị:**
  - Mục **Top Cases** (Thanh bên phải): Luôn giới hạn đúng **5 bài viết** có lượt xem cao nhất.
  - Mục **Related Cases** (Chân trang bài viết): Luôn giới hạn đúng **5 bài viết liên quan** nổi bật nhất.
  - Tiêu đề ngắn gọn chuẩn tiếng Anh: "Top Cases" và "Related Cases".
- **Độ tương phản tuyệt đối (Accessibility & Contrast):**
  - Banner nổi bật đầu trang (Featured Card): Văn bản luôn giữ màu trắng tinh tế (`#ffffff` / `#f4f4f5`) kèm đổ bóng sâu (`text-shadow`) trên cả nền đen lẫn nền trắng.
  - Chế độ đọc nền trắng: Toàn bộ chữ nội dung, danh sách gạch đầu dòng (bullet points), in đậm, in nghiêng, trích dẫn luôn hiển thị màu đen tuyền tương phản cao (`#09090b` / `#000000`), không bao giờ bị mờ nhạt.
  - Tùy chọn giao diện: Chỉ để 2 tùy chọn Nền Đen và Nền Trắng.

## 4. Hệ Thống Audio Kể Chuyện (Voice Narration)
- Tích hợp thanh tua thời gian thực (Scrubber Slider) tự động chạy mượt mà cùng đồng hồ đếm giây (`00:01`, `00:02`...).
- Có nút tua tới / tua lùi 15 giây.
- Nhấn Tạm dừng (Pause) và Tiếp tục (Play) phải giữ nguyên vị trí đang nghe dở, không bị nhảy lại từ đầu.
- Hỗ trợ 3 phong cách kể chuyện truyền cảm: *Noir Detective*, *Natural Storyteller*, *Forensic Profiler*.
