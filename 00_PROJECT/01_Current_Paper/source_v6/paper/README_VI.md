# Bản chỉnh sửa paper theo bộ thử tải

Đây là bản chỉnh sửa từ source `main.tex` trong BSMC.zip, đối chiếu với BSMC_v2.pdf và ghi chú trong draft.docx. Bản gốc và log đo không bị thay đổi.

## Mở và biên dịch

- `main.tex`: bài chính, template IEEE conference A4 hai cột.
- `supplement.tex`: tài liệu bổ sung, biên dịch riêng.
- `sections/`: nội dung bài được tách theo phần để dễ chỉnh sửa.
- `references.tex`: tài liệu tham khảo dạng thebibliography.
- `figures/`: ảnh robot và đồ thị PDF vector.
- `tables/`: các bảng LaTeX cùng CSV số liệu đầy đủ.

Upload toàn bộ thư mục source lên Overleaf, chọn `main.tex` làm Main document. Có thể dùng pdfLaTeX hoặc XeLaTeX; bản bàn giao đã biên dịch bằng Tectonic 0.16.9 (XeTeX). Muốn biên dịch phụ lục, đổi Main document sang `supplement.tex`. Không cần chạy Python hoặc MATLAB để biên dịch hai tài liệu vì hình và bảng đã được tạo sẵn.

Trong môi trường có Tectonic:

```text
tectonic main.tex
tectonic supplement.tex
```

Template được giữ theo source IEEE của nhóm; chưa giả định giới hạn trang của một hội nghị/tạp chí cụ thể.

## Bản sửa theo note thầy ngày 21/10/2026

- Bài chính: 8 trang, 6 hình, 5 bảng; bố cục IEEE hai cột.
- Phụ lục: 11 trang, gồm bảng chỉ số đầy đủ, kết quả cũ và hình chi tiết của cả 7 case.
- Hai PDF đã được biên dịch và kiểm tra trực quan từng trang. Bản cuối không có lỗi tham chiếu/citation chưa định nghĩa, thiếu ký tự hay nội dung tràn khung. Các cảnh báo giãn chữ của LaTeX đã được kiểm tra trên bản render.
- Gói ZIP gồm source, hình/bảng đã tạo sẵn, script phân tích và báo cáo kiểm tra. Không chứa dữ liệu thô hay môi trường Python; giữ các archive gốc để tái tạo phân tích.
- `audit/final_quality_report.json` trong gói source ghi số trang, kiểm tra tài nguyên và dấu vân tay PDF bàn giao.

## Thay đổi chính

1. Dùng tiêu đề theo note thầy, chỉ sửa lỗi lặp “Tracking Trajectory Tracking” và lỗi gõ “Siding”. Abstract được khôi phục nguyên văn 248 từ từ `draft.docx`, không thêm hoặc thay câu. Khối tác giả ba cột, tên/email, đơn vị, Graduate School và chú thích Corresponding author được khôi phục từ source gốc, đối chiếu PDF ban đầu.
2. Bổ sung ảnh 3D nguyên bản `amr_render/final_png/AMR_01_isometric.png` bên cạnh ảnh robot thật. Không suy ra thông số khối lượng/quán tính từ render vì kích thước của render là ước lượng.
3. Giữ L dưới dạng ký hiệu trong phương trình động học; giá trị 0.17 m được đưa vào phần thông số robot.
4. Bổ sung m, J_O, J_G, J_p, định lý trục song song và độ dịch trọng tâm; phân biệt offset tâm tải 5 cm với offset trọng tâm tổng.
5. Mô tả các hạng ghép động lực học của tải lệch tâm, servo tương đương và lực cản lăn đúng theo cấu hình đã lưu. Ghi rõ giả thiết hình học trong mô phỏng.
6. Chuyển trọng tâm bài sang 7 case hình tròn × 3 controller: 21 mô phỏng và 21 run robot thật. Kết quả cũ về vuông, số 8 và nhiễu được giữ trong phụ lục, không cộng vào bộ thử tải.
7. Sửa công thức SMC mô phỏng để khớp tín hiệu thực tế trong MAT. Phương trình SMC trong bản nguồn trước không khớp benchmark đã chạy.
8. Bổ sung bảng gain mô phỏng và bảng gain được log trên robot; giữ cả những trường hợp BSMC kém hơn Backstepping.
9. Tính lại RMSE từ CSV/MAT, tạo lại các hình so sánh bằng đồ thị vector, không làm mượt hoặc tối ưu dịch pha.
10. Sửa bảng LaTeX dang dở, thống nhất đơn vị, chú thích, thứ tự hình, tham chiếu và bố cục hai cột.

11. Rà soát 17 ghi chú trực tiếp trên PDF và các ý trong `draft.docx`: gộp số phương trình sai số/động học sai số, bổ sung căn cứ luật điều khiển, chuyển bảng gain vào phần thiết lập đánh giá, vẽ sơ đồ hai tầng và rút gọn caption. Xem `SUPERVISOR_NOTES_VI.md` để đối chiếu từng ý.

## Kết quả đối chiếu

- Đủ 21 CSV robot thật, ba controller cho từng case. Có một run với ba vòng liên tiếp cho mỗi tổ hợp; không phải ba lần lặp độc lập.
- Toàn bộ RMSE vị trí/hướng tính lại khớp file summary. Bộ lọc giữ đúng quy tắc logger: dữ liệu camera hữu hạn, age ≤ 0.30 s, |cmd_v| > 0.005 m/s, bỏ 5 s tính từ chuyển động đầu tiên.
- Đủ 21 lịch sử mô phỏng trong MAT. Các chỉ số tính lại khớp metrics.csv, sai lệch tối đa khoảng 4.8e-14 do số học dấu phẩy động.
- Tín hiệu SMC mô phỏng tái dựng từ trạng thái ước lượng và gain khớp dưới 2e-16.
- 24 kết quả mô phỏng bổ sung trong robustness_results cũng được đối chiếu RMSE với MAT.
- metrics.csv trong HINH_THU_TAI_7_CASE và matlab_sim/payload_results có cùng RMSE ở cả 21 hàng.
- BSMC tốt hơn Backstepping về RMSE vị trí ở cả sáu case có tải trong mô phỏng, nhưng chỉ ở 5/7 case thực nghiệm. Hai ngoại lệ thực nghiệm C1.0 và E1.0 được giữ và phân tích.

## Những điểm nhóm cần hoàn thiện trước khi nộp

**SMC phần cứng khác SMC mô phỏng.** Summary robot ghi k1=k2=k3=0 cho nhánh SMC, trong khi benchmark MATLAB có luật điều khiển riêng. Source hiện có không chứa đúng executable `smc_circle` đã dùng trong manifest. Bài ký hiệu nhánh log này là SMC_H và không kết luận BSMC vượt trội một SMC được tuning công bằng. Cần lưu đúng source đã triển khai và toàn bộ ROS parameters để kiểm tra tương đương triển khai. Không sửa lại nhãn dữ liệu hoặc số đo để che khác biệt này.

**Quán tính thực chưa được đo.** J0 và kích thước payload dùng trong MATLAB là giả thiết. Các trường base_jz và total_jz trong log vật lý để trống; không được điền bằng giá trị mô phỏng như số đo. Cần CAD có vật liệu/khối lượng đã gán hoặc đo thực để có Jz đáng tin cậy.

**Một run mỗi ô.** Ba vòng trong cùng run không cho phép suy ra độ lặp lại độc lập. Bài không báo mean ± std, p-value hoặc ý nghĩa thống kê cho bộ thử tải.

**Source mô phỏng hiện tại chưa đủ để khẳng định chạy lại độc lập.** File `matlab_sim/simulate_paper_case.m` trong workspace đang thiếu đoạn khởi tạo một số biến trước vòng lặp (chẳng hạn n và các trạng thái). Bản sửa paper kiểm chứng kết quả đã lưu trong MAT; không tuyên bố đã chạy lại simulation. Không thay đổi source điều khiển/mô phỏng ngoài phạm vi chỉnh paper. Nên khôi phục snapshot đã tạo kết quả trước khi công bố code.

**Metadata tác giả và template.** Tên, email, thứ tự và bố cục ba cột tác giả được giữ từ source; Graduate School nằm trong đơn vị của tác giả thứ nhất như PDF ban đầu. Nhóm nên đối chiếu cách viết tên và giới hạn trang theo nơi nộp cuối cùng.

## Nguồn dữ liệu và tái tạo hình

Script `analysis/build_assets.py` kiểm tra và tạo hình/bảng của bộ thử tải. `analysis/build_supplement.py` tạo phụ lục và kiểm tra MAT của bộ robustness cũ. Các script phân tích dùng Python với numpy, pandas, matplotlib và h5py; chỉ đọc kết quả có sẵn.

Các đường dẫn được thiết kế cho workspace hiện tại:

```text
Paper1/
  matlab_sim/payload_results/          # metrics.csv, scenario_parameters.csv, robustness_results.mat
  matlab_sim/robustness_results/       # bộ nhiễu/bất định đã lưu
  revision_20261019/
    inputs/bsmc/                      # BSMC.zip đã giải nén
    inputs/payload/set01/              # ZIP log tải đã giải nén
    paper/analysis/                    # script phân tích
    audit/                            # kết quả kiểm tra và SHA-256 log
```

Gói source LaTeX tự đủ để biên dịch; để chạy lại các script phân tích cần giữ các thư mục dữ liệu gốc ở cấu trúc trên. Không đóng gói môi trường Python, cache TeX hay thư viện cài đặt vào gói source.
