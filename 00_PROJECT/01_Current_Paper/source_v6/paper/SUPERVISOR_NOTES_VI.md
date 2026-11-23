# Đối chiếu sửa bài theo ghi chú của thầy

Bản cập nhật ngày 21/10/2026. Đối chiếu cả nội dung `draft.docx` và 17 ghi chú trực tiếp trên `BSMC_v2.pdf`. Nội dung sửa dưới đây thay thế bản bàn giao trước có abstract tự viết và khối tác giả gộp chung.

## Abstract, tiêu đề và tác giả

- **Abstract:** khôi phục nguyên văn 248 từ do thầy cung cấp trong `draft.docx`. Không thay câu, không chèn số liệu tải vào đoạn này. Đoạn đó cũng trùng với abstract trong source `main.tex` của BSMC.zip. Kiểm tra đối chiếu được lưu trong `audit/supervisor_alignment.json`.
- **Tiêu đề:** dùng “Research on Trajectory Tracking of a Differential-Drive Wheeled Mobile Robot Using Backstepping Control with Sliding-Mode-Inspired Compensation”. So với note, chỉ bỏ từ “Tracking” bị lặp và sửa “Siding” thành “Sliding”.
- **Tác giả:** khôi phục toàn bộ khối ba cột từ source ban đầu và đối chiếu trang 1 PDF: Trong Tai, Nguyen; Hoang Huy, Vu; Huynh Thang, Luu. Giữ email, thứ tự, ký hiệu 1/2/*, đơn vị và chữ “Graduate School” trong cột tác giả thứ nhất. Dòng “Corresponding author” nằm dưới khối tác giả như bản gốc.
- **Keywords:** khôi phục từ source ban đầu.

## Ghi chú trong PDF

| Trang gốc | Ghi chú của thầy | Cách xử lý trong bản sửa |
|---|---|---|
| 1 | Tiêu đề mới | Dùng tiêu đề theo note, sửa hai lỗi gõ nêu trên. |
| 2 | Bỏ giá trị L ở mô hình, đưa vào phần thiết lập | Giữ L ký hiệu trong phương trình (2); giá trị 0.17 m chỉ nêu ở phần thiết lập nền tảng IV-A. |
| 2 | Low level controller receives commands from host computer | Viết rõ luồng PC → ESP32/ESP-NOW → STM32, chuyển lệnh thành tham chiếu tốc độ bánh xe ở IV-A. |
| 2 | Tài liệu nào? PWM deadzone lớn vậy? | Bỏ khẳng định định lượng deadzone 12% thiếu chứng cứ; không trình bày nó như một thông số đã được xác thực. |
| 2 | Caption ngắn gọn | Rút caption hình robot và hình bố trí tải; chuyển phần giải thích cần thiết vào nội dung. |
| 3 | Đánh số 1 công thức cho nhóm sai số | Gộp ba thành phần sai số trong một phương trình, số (11). |
| 3 | Một công thức cho nhóm động học sai số | Gộp ba phương trình động học sai số trong một nhóm, số (12). |
| 3 | Luật nào, cơ sở nào; sign → sat để giảm chattering | Nêu cơ sở nominal tracking từ Kanayama/Jiang và ý tưởng boundary layer từ Utkin; giải thích saturation làm mềm chuyển mạch. Không gán luật bù đang triển khai thành một định lý reaching đã được chứng minh. |
| 3 | “are defined as:” | Dùng cách dẫn này trước hai nhóm phương trình. |
| 3 | Bỏ đoạn về tuning budget, lập bảng gain ở mô phỏng | Bảng gain số đặt trong IV-C Numerical conditions; bảng gain phần cứng đặt trong thiết lập nền tảng. Không khẳng định tuning budget ngang nhau. |
| 3 | Ý tưởng integral yaw-bias từ đâu? | Nêu đây là bổ sung trong source triển khai để xử lý sai lệch yaw kéo dài. Không tự gán nguồn học thuật hay hiệu quả đã chứng minh. Bộ dữ liệu hiện có chưa tách riêng ảnh hưởng của hiệu chỉnh này. |
| 3 | Văn phong đơn giản, dễ hiểu | Viết ngắn lại phần vai trò bù và phạm vi kết luận: nominal tạo tác động chính; bù bị chặn; đánh giá qua sai số và biến thiên lệnh. |
| 4 | Vẽ lại tầng trên/tầng dưới, highlight | Hình 3 được vẽ lại dạng vector: tầng cao màu xanh dương, tầng thấp màu xanh lá, cầu ESP-NOW ở giữa; có chiều lệnh và phản hồi. |
| 4 | Caption Hardware Architecture | Caption hình 3: “Hardware Architecture.” |
| 4 | Apparatus of WMR with AprilTag | Dùng đúng câu này cho ảnh robot thật, hình 1(b). |
| 4 | Có validation không? Cô đọng, chỉ đưa nội dung có chứng thực | Rút mô tả EKF/vision, bỏ khẳng định giảm reprojection error 74% và các lợi ích chưa có kiểm tra riêng. Nêu camera vừa là feedback vừa là nguồn đánh giá; không gọi là ground truth độc lập. |
| 4 | Cô đọng evaluation, thông tin chính và criteria | IV-B–D nêu quỹ đạo, 7 case, tần số, gain, số lần chạy, RMSE, activity và quy tắc lọc dữ liệu. Kết quả cũ tách trong phụ lục. |

## Các yêu cầu còn lại trong draft.docx

| Yêu cầu | Vị trí và bằng chứng |
|---|---|
| Abstract theo đoạn thầy đưa | Trang đầu; kiểm tra khớp nguyên văn source và bản xuất PDF. |
| Bổ sung disturbances / uncertainties / load | V-A: 7 case tải; V-B: kết quả force/torque và parameter uncertainty đã lưu; phụ lục S3: bảng bổ sung. Đây là phân tích dữ liệu đã chạy, không phải một lần chạy mô phỏng mới. |
| Mô hình WMR tóm gọn có tham khảo | II-A: mô hình động học có trích dẫn Campion; III-A: dẫn nguồn các thiết kế tracking làm cơ sở nominal. |
| m và Jz thay đổi với tải chính tâm/lệch tâm | II-B–C: tổng khối lượng, J_O, J_G, J_p, định lý trục song song, trọng tâm tổng và hạng ghép động lực học; bảng I đủ 7 case. Quán tính giả định được phân biệt với số đo thực. |
| L không ghi số trong phương trình (2) | Phương trình (2) giữ nguyên ký hiệu L. |

Các điểm chưa có dữ liệu xác thực được ghi rõ, không bổ sung số đo hoặc kết quả giả: quán tính thực, validation riêng của EKF/hiệu chỉnh yaw và độ lặp lại qua nhiều lần chạy độc lập. Các bảng số liệu tải không thay đổi trong lần sửa này.
