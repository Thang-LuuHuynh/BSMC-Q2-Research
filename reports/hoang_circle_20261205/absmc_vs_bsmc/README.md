# So sánh log BSMC Paper1 với ABSMC hiện tại

Đã tìm thấy log BSMC trong `/home/hoang/Paper1/Paper1-main`, gồm campaign tải ngày 10/10/2026 và nhiều campaign tháng 7. Sau khi người vận hành chỉ đúng thư mục, đã đọc toàn bộ bảy ca BSMC trong manifest tải `paper_runs/payload_circle/set01/payload_experiment_manifest.json`, đối chiếu ba lượt ABSMC N và ba ca khoảng 1.3 kg giữa/trước/sau hiện tại. Không chạy xe hoặc sửa controller khi so sánh.

## Kết quả tính lại cùng cửa sổ

Dùng camera position RMSE Euclidean trực tiếp từ `camera_x/y` và `desired_x/y` cache cùng dòng logger; chỉ mẫu hữu hạn, cmd_v>0.005, tuổi camera 0–0.3 s. Góc reference unwrap từ desired_yaw hữu hạn đầu tiên. Cửa sổ vòng đầu 0–360° gồm startup; steady 360–700° báo riêng. Không dùng số summary cả ba/năm vòng để so với vòng đầu của ABSMC.

| BSMC lịch sử 10/10, mỗi cấu hình một run | Camera RMSE vòng đầu cm | Camera RMSE 360–700° cm |
|---|---:|---:|
| Không tải | 2.474 | 2.561 |
| 0.5 kg giữa | 2.479 | 2.554 |
| 1.0 kg giữa | 5.705 | 3.112 |
| 1.5 kg giữa | 2.619 | 2.828 |
| 0.5 kg trước 5 cm | 2.345 | 2.607 |
| 1.0 kg trước 5 cm | 2.694 | 2.948 |
| 1.5 kg trước 5 cm | 2.927 | 3.226 |

Các log BSMC trên có summary valid=true, lệnh ba vòng, cửa sổ vòng đầu và 360–700° đủ độ phủ. Bảng giữ cả ca 1.0 kg giữa có startup kém, không bỏ để chọn kết quả đẹp. Manifest/tóm tắt là bằng chứng lịch sử, không xác minh độc lập chất lượng cơ khí/thử tải khi đó.

| ABSMC hiện tại, cùng cách tính camera | Camera RMSE vòng đầu cm | Camera RMSE 360–700° cm |
|---|---:|---:|
| N lượt 1 | 2.155 | 1.687 |
| N lượt 2 | 2.372 | 2.014 |
| N lượt 3 | 2.214 | 1.827 |
| Khoảng 1.3 kg giữa | 2.659 | Không đủ cửa sổ |
| Khoảng 1.3 kg trước 5 cm | Hủy ở reference 28.263°, không đủ vòng | Không đủ cửa sổ |
| Khoảng 1.3 kg sau 5 cm | 2.531 | Không đủ cửa sổ |

ABSMC N trung bình vòng đầu 2.247 cm, thấp hơn số BSMC N lịch sử 2.474 cm khoảng 9.17%; steady trung bình 1.843 so với 2.561 cm, thấp hơn khoảng 28.06%. Đây chỉ là chênh lệch giữa log ở hai campaign, không phải bằng chứng thống kê hay hiệu ứng riêng của thuật toán thích nghi.

Log BSMC 1.5 kg lệch trước 5 cm đã hoàn thành, còn ABSMC khoảng 1.3 kg lệch trước vừa bị hủy. Do đó dữ liệu hiện tại không hỗ trợ kết luận ABSMC vượt BSMC ở mọi tải; cũng không đủ để kết luận BSMC giải quyết được lỗi chuyển động hiện tại. Lỗi encoder/camera/gyro ở lượt ABSMC lệch trước vẫn cần được kiểm tra trực tiếp.

## Giới hạn so sánh

- BSMC và ABSMC khác ngày, mức tải và khối lượng nền: campaign cũ khai báo base_mass=1.55 kg, khối lượng nền hiện tại chưa cân lại (mô hình Q2 trước đó dùng nominal 1.899 kg). Không coi hai cấu hình đã được ghép điều kiện như nhau.
- Chưa xác minh firmware, cơ khí, pin/sàn, frame/điểm đo và homography lịch sử giống hiện tại. Không mặc định camera cũ và mới đã hiệu chuẩn tương đương chỉ vì cùng tên node.
- BSMC lịch sử max_w=0.85; ABSMC hiện tại 0.80. Gain nền và nhánh bù khác nhau. Không suy ra riêng tác dụng thích nghi.
- Không có tải chính xác 1.3 kg hoặc offset sau trong campaign BSMC bảy ca được chọn. Không nội suy hiệu năng từ 1.0/1.5 kg để giả tạo log 1.3 kg.
- Camera cấp dữ liệu cho EKF. JSON có thêm EKF RMSE tính lại từ pose cache, khác metrics error_ex/error_ey tại callback controller của báo cáo từng ca; không trộn hai định nghĩa hoặc ghi đè kết quả cũ.
- Bộ lọc hoàn tất cửa sổ cho phép sai lệch biên 0.5° do sampling 25 Hz, đồng thời yêu cầu run finished; ca hủy vẫn đánh dấu partial.

[JSON chi tiết](historical_comparison.json), [CSV](historical_comparison.csv), [đồ thị vòng đầu nominal](nominal_first_lap.png), [PDF](nominal_first_lap.pdf). Script tái lập: `bench/compare_paper1_bsmc_absmc.py`. Các CSV nguồn và manifest lịch sử được lưu SHA-256 trong kết quả để truy vết; không sửa raw hoặc summary cũ.

## Profile và ca chạy mới nếu cần sau này

[Đề xuất ca cụ thể](proposal.json) trước đó dùng tải cuối cùng khoảng 1.3 kg lệch sau 5 cm; chưa thực thi BSMC mới. Yêu cầu tìm log không được dùng để tự cho xe chạy.

| Nội dung | ABSMC hiện chạy | BSMC hiện có trong clone |
|---|---|---|
| Sliding gain | Kh1/Kh2 thích nghi trong trần của V4 | Ks1=0.024, Ks2=0.050 cố định qua paper runner |
| Gain nền | V4 k1=0.35, k2=6, k3=2 | k1=1.163, k2=4.499, k3=3.300 |
| Bù bổ sung | Theo thuật toán Q2 và adapter hiện hành | Bù tích phân yaw và phản hồi bán kính |
| Log cùng tải cuối | Một vòng hoàn tất, camera/EKF RMSE 2.531/2.269 cm | Chưa có |

Phải dùng entrypoint BSMC paper runner: gọi trực tiếp lớp BSMCCircle với mặc định Ks1=Ks2=0 sẽ thành baseline Backstepping, không đại diện BSMC đã có sliding gain. BSMC default max_w=0.85 vượt cap repository 0.80, nên ca đề xuất ghi rõ max_w=0.80; không khởi động mặc định đó trên xe. BSMC tự bắt đầu khi có odometry và không có service enable như ABSMC; cần giám sát/arming thích hợp trước chạy.

Ca đề xuất: một vòng R=1 m, v_ref=0.108 m/s, 25 Hz, startup 1 s, settle 2 s, ramp 2 s; camera calibration Paper1/EKF như ABSMC; cùng tải khoảng 1.3 kg sau 5 cm, Home cùng dung sai; giới hạn controller 0.18/0.80, bridge 0.22/0.80; giữ ngưỡng 15 cm, STOP, chống đảo bánh, freshness, publisher count và ghi CSV/bag. Camera/dashboard hiển thị.

So cả hai bằng cửa sổ vòng đầu 0–360° gồm startup, tách rõ kết quả hủy và cả vòng; báo RMSE/max camera và EKF, sai số hướng, dao động lệnh, saturation và hoàn thành. Không so đoạn hủy với vòng đầy đủ; camera cấp dữ liệu EKF, không độc lập ground truth. Một lượt mỗi bộ chưa đủ kết luận ưu thế thống kê. Do gain nền và các nhánh bù cũng khác, đây là so sánh hai controller triển khai, không phải phép chứng minh riêng tác dụng thích nghi.

Không phát lệnh, không đổi gain/giới hạn hoặc cài đặt lên xe trong bước chuẩn bị này. Chưa có backup offline mới.
