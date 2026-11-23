# Bản paper tích hợp đầy đủ — 04/11/2026

## Cập nhật hình 3D không dây

Hình 3D được render lại trực tiếp từ mã Blender gốc, bỏ các dây encoder, dây tín hiệu, dây pin, dây nguồn bộ chuyển đổi và đầu cắm rời đi cùng dây. Giữ nguyên góc nhìn, tấm sàn, trụ, bánh xe, caster, pin và các khối mạch điện. Caption Hình 1 ghi rõ đã lược bỏ dây để thể hiện cấu trúc. File `figures/robot_3d_clean.png` là hình được dùng trong bản này; `analysis/build_amr_clean.py` là mã dựng Blender tương ứng. Chi tiết đối tượng đã loại bỏ nằm trong `audit/removed_objects.json`.

## Cập nhật ảnh phần cứng thực tế

Ảnh thực tế trong Hình 1 được thay bằng ảnh chính diện mới do nhóm cung cấp. Các số và đường chỉ trên cả ảnh 3D lẫn ảnh thật được bỏ vì chúng chỉ là callout minh họa, không phải ký hiệu hoặc thông số bắt buộc. Caption mô tả trực tiếp các thành phần nhìn thấy, còn chức năng phần cứng được trình bày trong sơ đồ kiến trúc và bảng thành phần.

## Nội dung bàn giao

Bài chính khôi phục so sánh Backstepping, SMC và BSMC trên quỹ đạo tròn, vuông và số 8, gồm mô phỏng, đồ thị thực nghiệm gốc, sai số, tín hiệu điều khiển và bảng kết quả. Bộ 7 case tải hình tròn và mô hình khối lượng/quán tính được giữ lại. Thêm ảnh 3D sạch dây và ảnh phần cứng mới không có số đánh dấu, bảng chức năng phần cứng, cùng phần phân tích quá độ khởi động.

Abstract giữ nguyên văn 248 từ của thầy. Tên, email, thứ tự và bố cục ba cột tác giả giữ theo source gốc; Graduate School vẫn thuộc tác giả thứ nhất.

Người dùng xác nhận tải được đặt trước mỗi lần chạy. Vì vậy bài phân tích quá độ khởi động dưới tải cố định, không gọi đó là đáp ứng sau bước thay đổi tải. Không tạo hoặc suy diễn log đổi tải giữa lúc chạy.

## Biên dịch

Upload toàn bộ nội dung ZIP lên Overleaf, chọn `main.tex` làm Main document và XeLaTeX làm compiler. Không cần chạy Python/MATLAB để biên dịch: hình và bảng đã tạo sẵn. Bản bàn giao biên dịch bằng Tectonic 0.16.9 (XeTeX).

Các thư mục: `sections/` chứa nội dung; `figures/` chứa hình được bài dùng; `tables/` chứa bảng LaTeX và CSV; `audit/` chứa kiểm tra dữ liệu, cấu hình và báo cáo chất lượng.

## Chỉ số đánh giá bổ sung

- RMSE vị trí và hướng, sai số vị trí cực đại, IAE, ISE, biến thiên lệnh góc theo thời gian.
- Quá độ 0–10 s: đỉnh sai số, IAE, ISE, tỷ lệ thời gian dưới ngưỡng 5 cm và thời điểm duy trì dải 5 cm tới cuối cửa sổ, xét sau giây thứ 2.
- Tất cả 42 bản ghi có trong `tables/startup_metrics.csv`; bảng trong bài trình bày đỉnh, IAE và thời gian duy trì dải cho cả 21 mô phỏng và 21 run thật.
- NR: không đạt tiêu chí trong cửa sổ; ND: không đủ dữ liệu liên tục. E1.0 BSMC thật có 9,88 s dữ liệu hợp lệ, các trường hợp khác đủ 10,00 s. Không nối tích phân qua khoảng thiếu dữ liệu.

## Cách đọc kết quả

Một run mỗi ô thử tải, ba vòng liên tiếp mỗi run thật; không phải ba lần lặp độc lập. Bộ thực nghiệm tròn/vuông/số 8 cũ có số vòng và lựa chọn run khác nhau, được nhận diện riêng trong bài. SMC vuông cũ là tuning pilot. SMC phần cứng trong chiến dịch tải (SMC_H) khác benchmark SMC mô phỏng; giữ nguyên nhãn/giá trị log và không khẳng định tương đương triển khai.

Camera tham gia cả feedback và đánh giá nên không phải ground truth độc lập. Quán tính vật lý chưa đo; quán tính hình chữ nhật là giả thiết mô phỏng. Phần quá độ giữ cả các trường hợp BSMC kém hơn Backstepping, đặc biệt C1.0.

## Nguồn và khả năng tái tạo

Script `analysis/build_integrated.py` đọc log đã có, tái tạo đồ thị mô phỏng tròn/vuông/số 8, đối chiếu RMSE của 15 lịch sử cũ và tính 42 hàng chỉ số quá độ. Script không chạy lại mô phỏng hoặc robot. Các hình thực nghiệm cũ được giữ nguyên từ gói xuất của nhóm, có legend riêng; màu của chúng khác hình mô phỏng/thử tải đã vẽ lại.

Script dành cho cấu trúc workspace hiện tại:

```text
Paper1/
  matlab_sim/payload_results/robustness_results.mat
  revision_20261019/
    inputs/bsmc/
    inputs/payload/set01/
    tools/pydeps/
  revision_20261024/paper/analysis/build_integrated.py
```

Gói source không chứa log thô, môi trường Python hay snapshot mã mô phỏng. Giữ các ZIP/MAT/CSV gốc nếu muốn chạy lại phân tích. Đối chiếu dữ liệu thử tải và robustness trước đây được giữ trong `audit/` với ngày kiểm tra gốc. File MATLAB hiện tại `simulate_paper_case.m` thiếu một số khởi tạo; bài chỉ kiểm chứng kết quả đã lưu, không tuyên bố đã chạy lại chiến dịch.

Template IEEE hai cột được giữ từ source. Đây là bản đầy đủ để thầy duyệt nội dung; chưa áp dụng giới hạn trang của một nơi nộp cụ thể. Các tệp gốc và bản sửa trước không bị ghi đè.
