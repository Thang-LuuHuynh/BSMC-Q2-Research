# Bàn giao thực nghiệm ABSMC trên AGV · 25/11/2026

**Mở đầu buổi bằng thử ESP-NOW trên bàn, với STM32 tách khỏi Rover.** Trạng thái chuẩn bị trước phép thử radio ngày 24/11 (xem kết quả cập nhật trong HANDOFF.md): 12/12 bài test Python của ABSMC đạt trên máy Ubuntu này. Công cụ thử link đã đạt trên cặp cổng serial giả lập. Các ô kết quả phần cứng bên dưới đang trống.

| Mốc | Bằng chứng cần lưu | Trạng thái |
|---|---|---|
| Base mới được nạp và nhận diện | Mã bo, sao lưu đã kiểm tra, phiên bản sketch/core, log khởi động | Ảnh Serial Monitor xác nhận sketch thử chạy trên Base mới; chưa có bằng chứng về bản backup flash |
| Link hai chiều | File JSONL có hai dòng PASS tại hai đầu thực, mã run, khoảng cách | Base → Rover đã đạt ở tầng MAC; chờ đối chiếu STOP tại UART và DATA chiều về |
| Xe đã lắp sàn tải | Phiếu cân và log nhận dạng N, sau đó E1.5 | Chờ đo |
| ABSMC trên xe | Biên bản STOP, đảo chiều, watchdog, log pilot N và E1.5 | Chưa nghiệm thu |
| Bộ kết quả paper | Ma trận khóa trước, log độc lập, bảng tổng hợp và checksum | Chưa thu |

## 1. Thao tác đầu buổi với ESP32 mới

1. Chuẩn bị cáp USB dữ liệu, bo mới làm Base, Rover hiện có, USB–UART mức logic 3,3 V và hai cổng USB. Ghi model/chip, dung lượng flash, port theo `ls -l /dev/serial/by-id/`, phiên bản Arduino core. Đánh dấu hai bo. Tắt nguồn động lực, tháo cả dây UART nối STM32 trước khi lắp mạch thử.
2. Đọc MAC Wi-Fi STA của từng bo bằng công cụ đọc thông tin chip phù hợp. Lưu cục bộ. Đối chiếu **ROVER_MAC trong sketch Base** với bo Rover và **BASE_MAC trong sketch Rover** với bo Base mới. Thay Base thường làm chiều về trỏ vào MAC cũ. Xác minh firmware thực sự có trên Rover cùng với thông tin trong source.
3. Chọn đúng sketch Base gốc trong workspace Ubuntu (bản kiểm tra radio trong repo: [Base radio test](esp32_base/esp32_base_radio_test/esp32_base_radio_test.ino)) và Rover trong workspace Ubuntu ngay ở gốc Q2. Với mỗi bo cần ghi flash, đọc và sao lưu toàn bộ flash đúng dung lượng, kiểm tra kích thước và checksum, lưu bản phục hồi cùng thông tin board/core. Build với đúng board và phiên bản core tương thích chữ ký callback. Ghi lại port và kết quả compile. Chỉ upload vào bo đã xác định sau khi người vận hành xác nhận riêng bo và bản backup. Nếu cần cập nhật peer ở Rover, đây là lần flash thứ hai, có backup và xác nhận riêng.
4. Cấp nguồn logic cho Rover bằng USB. USB–UART thay cho STM32: TX của adapter → RX GPIO16 của Rover, RX của adapter ← TX GPIO17, nối chung GND. Để chân cấp nguồn của adapter hở khi Rover đã được cấp nguồn. USB của Base là đầu máy tính. Cổng USB debug sẵn trên Rover và cổng USB–UART nối GPIO16/17 là hai cổng khác nhau. Đóng Serial Monitor và mọi bridge đang giữ hai cổng thử.
5. Chạy tại gốc Q2, thay hai biến cổng bằng đường dẫn thực đã nhận diện. Lệnh tạo thư mục riêng trên ext4. Chạy lại trong thư mục run mới. File kết quả ghi rõ đây là dữ liệu giả lập STM32 trên bàn.

```bash
mkdir -p "$HOME/exp_logs"
run_dir=$(mktemp -d "$HOME/exp_logs/$(date +%Y%m%d_%H%M%S)_espnow_XXXXXX")
python3 bench/espnow_check.py --base "$BASE_PORT" --rover-uart "$ROVER_UART_PORT" --log "$run_dir/link.jsonl"
```

Công cụ gửi đúng dòng STOP từ Base USB và kiểm tra byte nhận ở UART của Rover. Tiếp theo, nó bơm một dòng DATA có mã nhận diện mới vào UART của Rover rồi so khớp dòng về Base USB. Chỉ xác nhận hai chiều khi cả hai PASS. Nếu chỉ chiều về lỗi, kiểm tra trước BASE_MAC trên Rover và chân TX adapter → GPIO16. Nếu chiều đi lỗi, kiểm tra ROVER_MAC trên Base và đường GPIO17 → RX adapter. Kiểm tra kênh radio, nguồn và đúng cổng nếu cả hai lỗi. Lưu cả lượt lỗi. Hai dòng PASS xác nhận hai lượt truyền tại điều kiện đã ghi. Phép đo loss/jitter cần chuỗi gói, thời lượng, cách đếm và timestamp riêng. STOP qua UART giả chỉ xác nhận truyền frame. Nghiệm thu dừng cơ cấu chấp hành là bước khác.

## 2. Lấy các thông số thiếu

- **Khối lượng không tải mới**. Lắp đủ sàn tải, pin, cảm biến và phụ kiện như lúc chạy, tháo khối tải. Ghi cấu hình, ảnh, độ chia cân và tare. Đặt toàn xe lên cân, nhấc đặt lại ba lần; lưu từng số, trung bình và khoảng dao động với đơn vị kg. Dùng kết quả cho m0_new. Số 5,20 kg thuộc cấu hình cũ.
- **Tv và Tω trên sàn**. Sau nghiệm thu dừng và được duyệt đúng bài, bắt đầu ở N. Tách bước vận tốc thẳng (ω = 0) và bước quay (v = 0). Ghi lệnh trước/sau giới hạn, dấu sau bridge, mẫu encoder trái/phải và gyro gốc, vận tốc suy ra và EKF trên cùng dòng thời gian. Cho xe đứng yên ghi nền, đánh dấu đúng thời điểm truyền bước, ghi đến khi xác lập rồi dừng, tiếp tục ghi đến khi xe đứng yên. Ghi pin, mặt sàn và chiều chạy. Chốt biên độ, thời lượng và giới hạn không gian trước khi bật truyền động. Xe nâng bánh chỉ dùng kiểm tra dấu và dừng. Đáp ứng trên sàn mới đại diện xe mang tải.
- Đề xuất năm lượt độc lập mỗi kênh cho N rồi E1.5, sau pilot và xác nhận tải gá chắc. Dùng mốc 63,2% của **thay đổi thực đo từ nền đến xác lập**, ước lượng riêng trễ từ lúc gửi lệnh và hằng số thời gian; đối chiếu fit bậc một có trễ. Lưu gain tĩnh, sai số fit và từng lượt. Nếu không đạt plateau, đánh dấu lượt thiếu điều kiện nhận dạng. Giữ raw để phân biệt trễ cơ khí, EMA và EKF. Các giá trị 0,296 s và 0,642 s thuộc xe cũ.
- `Code_moi_nhat/step_test.py` (bản workspace Ubuntu) là tài liệu tham khảo. Bản này tự phát lệnh, tự đảo chiều, có timer 0,05 s và dùng 63,2% giá trị đặt. Cần launcher từng ca và logger phù hợp trước khi dùng trên xe mới.
- Khi có phép đo, tạo cấu hình riêng cho xe mới và giữ cấu hình tái tạo paper cũ. Với 0,5/1,0/1,5 kg, dùng Jp tại tâm khối lần lượt 0,000438208 / 0,002196167 / 0,002634375 kg·m². Với tải lệch, cộng thành phần trục song song riêng. Kiểm tra quán tính nền của xe mới và ghi nguồn hoặc giả thiết nếu chưa đo. Chạy lại Sim-0, MATLAB 20 seed có nhiễu với Circle_Commissioning và các ablation; lưu đầu ra theo mã phiên bản.

## 3. Từ code cũ tới pilot ABSMC

Nguồn thuật toán là [absmc_hw_integration](00_PROJECT/02_Q2_Development/absmc_hw_integration/); các node BSMC trong [amr_control](info/Paper1-main/Paper1-main/src/amr_control/) cung cấp giao tiếp ROS, ghi log và đối chứng. Node ROS 2 absmc_circle đã được đóng gói trong Code_moi_nhat, build bằng colcon và thử trên ROS domain cô lập bằng odometry tổng hợp. Đầu ra mặc định là /absmc/candidate_cmd. Service /absmc_circle/enable (std_srvs/SetBool) bật một lượt khi EKF còn tươi; pause hoặc mất odometry dừng và yêu cầu bật lại. Node xuất /desired_trajectory, /tracking_error và /absmc/diagnostics. Chưa nghiệm thu kết nối bridge và động lực thực. Bridge cũ mặc định cho phép 0,25 m/s và 0,90 rad/s, cao hơn biên Q2. Hiệu chỉnh bánh trái 1,22 đã xuất hiện ở STM32; xác minh đúng tầng để tránh nhân hai lần. Dùng Circle_Commissioning cho pilot đường tròn; chứng chỉ có điều kiện và không bao phủ đỉnh sai số E1.5. Mã tham khảo mặc định khởi tạo gain MATLAB và tắt chặn đảo chiều, nên phải chọn tường minh khi tích hợp.

1. Đã build node ROS 2 bọc controller hiện có và thử với quỹ đạo tròn, pose tổng hợp. Tiếp theo replay log thực không nối serial. Dùng timer 25 Hz; bảo toàn timestamp nguồn, giá trị lệnh trước/sau giới hạn, trạng thái gain, pause và reset. So với vector tham chiếu. Cùng lúc chỉ một nguồn lệnh được phép điều khiển bridge.
2. Kiểm tra đường dừng từ pause, timeout và shutdown đến đúng bytes STOP CR LF trên cổng thử. Watchdog của bridge cũ đang gửi CMD với hai số 0; adapter mô phỏng đã có format STOP. Đối chiếu giới hạn toàn tuyến với quy định 0,22 m/s, 0,80 rad/s, hệ số bánh trái 1,22, quy ước dấu quay và xử lý đảo chiều. Việc đổi gain, giới hạn hay watchdog STM32 cần phê duyệt cụ thể. Trong bản STM32 info/main.c được rà soát, chưa tìm thấy timeout tự xóa setpoint khi mất lệnh. Firmware đang nạp chưa được đối chiếu. Mất radio có thể chặn chính gói STOP; xác minh dừng độc lập tại xe, có người giữ ngắt động lực.
3. Sau duyệt đúng ca, nâng bánh kiểm tra chiều từng bánh, dừng lúc pause, mất lệnh, mất link, EKF cũ và khi tiến trình thoát. Ghi lệnh thực ở đầu STM32, RPM về zero và thời gian dừng. Sau đó mới duyệt pilot Circle trên sàn, đường chạy có vùng trống và người giám sát; N trước, E1.5 sau. Tách pilot khỏi bộ phân tích chính.
4. Đối chiếu [ghi chú của thầy](00_PROJECT/01_Current_Paper/source_v6/paper/SUPERVISOR_NOTES_VI.md), [rà soát 18/11](00_PROJECT/03_Reviews_and_Plans/workspace_reviews/18thang11_content.md) và [lý thuyết/tích hợp Q2](00_PROJECT/02_Q2_Development/ABSMC_Q2_Hardware_Integration_and_Servo_Theory_VI.md). Tài liệu v6 nói về BSMC. Mọi thay đổi luật ABSMC cần có yêu cầu gốc, so phương trình với MATLAB/Python, test golden và rà lại giả thiết chứng minh trước khi đổi code điều khiển xe.

## 4. Từng lượt thử cho paper

| Ca Circle | Bố trí ngoài đời |
|---|---|
| N | Xe đủ phụ kiện, sàn trống |
| C0.5, C1.0, C1.5 | Gá lần lượt 0,5 / 1,0 / 1,5 kg có tâm tại mốc tâm theo quy ước mô hình |
| E0.5, E1.0, E1.5 | Gá cùng khối lượng, tâm tải tiến 5 cm theo trục dọc, lệch ngang bằng 0; đánh dấu mốc và chụp vị trí |

### Phạm vi chốt theo Word Q2, Phần B mục 3

Nguồn chính là [BSMC_SCIE_Q2_Full_Draft_and_Execution_Plan.docx](00_PROJECT/02_Q2_Development/BSMC_SCIE_Q2_Full_Draft_and_Execution_Plan.docx). Phần A mô tả ba quỹ đạo và bảy mức tải của toàn nghiên cứu. Phần B mục 3 quy định các gói cần bổ sung trên xe:

**Phiên bản ghi vào manifest.** Blueprint PT (9)–(11) dùng sigma2 = wrap(e_theta + c e_y). Node đã build dùng [ABSMC-Repaired R0–R3b](00_PROJECT/02_Q2_Development/ABSMC_Q2_Lyapunov.md) với eta_theta = sin(e_theta) + mu k2 e_y cos(e_theta) và phép chiếu gain. Đối chiếu bản thảo với luật thực thi và phạm vi định lý. Các con số 31,6% và >55% trong abstract của blueprint cần được kiểm tra bằng kết quả đúng bộ đối chứng, cửa sổ và số lượt. Không dùng chúng làm tiêu chí chọn hoặc loại run.

- **Exp-1** gồm N, C1.0, C1.5 và E1.5 × BS, BSMC-Fixed, ABSMC × năm lượt độc lập = **60 lượt** cho một quỹ đạo. Word quy định bốn tải và số lần lặp; nhóm chọn Circle đầu tiên theo hồ sơ commissioning. Pin >80% và caster thẳng trước từng lượt. Ghi rõ điều kiện ban đầu và thứ tự controller trong khối. Báo Mean ± SD giữa năm lượt của từng ô. Phần VI tách startup 0–10 s (E_pk,10, IAE_10, T_5,10), steady tracking (E_p, E_theta, A_omega) và recovery. Lưu reference, pose, yaw, omega command, thời điểm tracking bắt đầu và coverage để tính lại. Tính theo định nghĩa chỉ số của repo, đặc biệt giữ trường hợp không đạt tiêu chí hồi phục. 105 lượt là phương án mở rộng bảy tải.
- **Exp-2** là Circle, khởi đầu N; theo đồng hồ tracking, ở 30 s thêm **1,0 kg lệch trước 5 cm**, tổng cửa sổ ghi liên tục 60 s. Ghi timestamp sự kiện thực, pose/reference, gain thích nghi, lệnh trước/sau giới hạn, độ vọt lố và settling time theo tiêu chí chốt trước. Sim-2 dùng **1,5 kg ở 25 s**. Hai ca cần mã riêng. Chỉ xếp lịch chạy thật khi có cơ cấu chuyển tải an toàn đã thử tĩnh và duyệt đúng ca; không yêu cầu người vận hành đưa tay vào đường chạy. Số lượt lặp Exp-2 chưa được ấn định ở B.3.
- **Exp-3** là cấu hình compensation-only với k1=k2=k3=0, ba lượt N và ba lượt E1.5 = **6 lượt**. Lưu mã nguồn, profile và lệnh thực. Tài liệu phân biệt cấu hình này với full SMC trong mô phỏng. Phải đối chiếu phương trình trước khi chọn executable, không đưa ba giá trị 0 vào ABSMC đang dùng. Mọi thay đổi gain cần phê duyệt.
- Mục VI cũng nhắc phục hồi sau dịch chuyển pose cưỡng bức; sự kiện này khác đổi tải. Khi cần kết luận riêng, khóa biên độ, cách đánh dấu và tiêu chuẩn hồi phục của protocol trước khi thu.
- **Kiểm tra dữ liệu trước buổi chạy:** paper_data_logger mặc định nhận /bsmc_diagnostics; ABSMC phát /absmc/diagnostics với kiểu và schema riêng. Lưu rosbag của topic gốc, gồm cả /absmc/candidate_cmd (đề xuất) và /cmd_vel_robot (bridge đã ghi xuống serial). Xác nhận số message từng topic bằng ros2 bag info và đọc thử trước khi tính ca chính thức. Ghi sự kiện và metadata cùng mã run. Không dùng lệnh candidate để suy ra xe đã nhận lệnh.
- Phiếu xe mới ghi khối lượng cũ 1,55 kg, HANDOFF ghi 5,20 kg; chưa có cơ sở gán số nào cho cấu hình sàn tải hiện tại. Cân lại. Khối 1,5 kg là hai khối 1,0 + 0,5 kg xếp chồng, ghi cả vị trí gá và chiều lệch.

**Quyết định sau phản biện DeepSeek → Antigravity → Codex.** Chọn trước RMSE vị trí khi bám ổn định ở E1.5, ABSMC so với BSMC-Fixed, làm so sánh chính. Exp-1 gồm 5 khối; mỗi khối đủ 12 tổ hợp, hoán đổi thứ tự controller và cân bằng thứ tự tải khi khả thi. Giữ mã khối, trình bày từng lượt và độ bất định của chênh lệch ghép cặp. Exp-2 đề xuất 5 cặp ABSMC/BSMC-Fixed = 10 lượt, cùng mục tiêu 30 s và ghi timestamp thực; đây là quyết định thiết kế của nhóm. Báo cả lượt chưa hồi phục trong cửa sổ quan sát. Exp-3 giữ 6 lượt mô tả. Tổng kế hoạch 76 lượt chính thức ngoài pilot và nhận dạng servo. Số lượt không bảo đảm power hoặc quyết định xuất bản. Pilot N rồi E1.5 dùng kiểm tra kỹ thuật. Tuân thủ riêng điều kiện nghiệm thu trong mục 5.2 tài liệu tích hợp. Giữ hồ sơ mọi run bị dừng và lý do. Giới hạn kết luận phần cứng ở tải, quỹ đạo và đối chứng thực sự đã đo.

**Thu một bag đứng yên để kiểm tra trước.** Khi các node cảm biến đã chạy và động lực đã cô lập, lệnh dưới chỉ đăng ký đọc topic. Chọn thư mục mới; dừng ghi bằng Ctrl-C, sau đó đọc phần danh sách topic và số mẫu. Trong ca đứng yên không bật controller, các topic lệnh, tham chiếu hoặc thích nghi có thể chưa có mẫu. Trong pilot phải kiểm tra lại những topic đó.

```bash
mkdir -p "$HOME/exp_logs"
run_dir=$(mktemp -d "$HOME/exp_logs/$(date +%Y%m%d_%H%M%S)_static_XXXXXX")
ros2 bag record -o "$run_dir/bag" /robot_state /espnow_link /odom_raw /odom_camera /odometry/filtered /desired_trajectory /tracking_error /cmd_vel /cmd_vel_robot /absmc/candidate_cmd /absmc/diagnostics
ros2 bag info "$run_dir/bag"
```

Mỗi lượt: gá tải lúc xe dừng → đặt xe đúng mốc đầu và hướng → ghi pin/tải/sàn/cấu hình → tạo run ID và **bật ghi trước khi arm** → lấy nền đứng yên và kiểm tra cảm biến/log → đánh dấu start tracking → hoàn thành số vòng định trước → dừng → tiếp tục ghi đến khi RPM về zero → chốt trạng thái completed/aborted, lý do và checksum. Reset trạng thái thích nghi và pose khởi đầu cho lượt kế. Hoán đổi thứ tự controller giữa các khối khi đã qua pilot. Ba vòng liên tiếp trong một lần bật controller vẫn là một lượt.

Có thể dùng ngay [paper_data_logger.py](info/Paper1-main/Paper1-main/src/amr_control/amr_control/paper_data_logger.py) cho CSV đồng bộ 25 Hz. Logger riêng này đã có ba cột RPM/gyro và robot_state_stamp; bản CSV nhúng cũ có schema khác. CSV lấy mẫu lại giá trị mới nhất. Khi nhận dạng servo, ghi thêm luồng gốc theo từng gói (ví dụ rosbag các topic /robot_state, /espnow_link, /cmd_vel_robot, /cmd_vel, /odom_raw, /odometry/filtered sau khi kiểm tra tên bằng ROS graph). Giữ timestamp nhận tại PC và timestamp nguồn riêng; DATA bốn trường không chứa seq hay timestamp robot. Khi package đã build đúng trên ext4, lệnh riêng dưới đây chỉ mở logger. Cần đặt run_dir đến một thư mục run mới trước khi gọi. Với firmware đã rà, RPM truyền về đã qua lọc trên STM32; từ “thô” ở đây chỉ mẫu nhận từ serial trước bộ lọc phía PC.

```bash
ros2 run amr_control paper_data_logger --ros-args -p output_dir:="$run_dir" -p run_id:="$(basename "$run_dir")" -p sample_rate:=25.0
```

Lưu CSV thô và manifest tại `~/exp_logs/YYYYMMDD_HHMMSS_<run_id>/` trên ext4. Ghi phiên bản nguồn hoặc SHA-256 các source nếu workspace thiếu Git, profile, calibration, tải, offset, m0, pin; thời điểm lệnh, ref, pose, tuổi ảnh/EKF, rpm_l_x10, rpm_r_x10, gyro_z_x1000, Kh1/Kh2, saturation, STOP và sự kiện abort. Sao lưu bản nguyên trạng và SHA-256 sang USB/NTFS, kiểm tra checksum ở đích. Tách log test link khỏi log thực nghiệm. Khóa trước RMSE vị trí ở cửa sổ tracking chính, báo riêng startup, sai số hướng, effort, clipping, coverage và run bị dừng. Báo từng run và độ phân tán; ghép cặp theo khối khi có thiết kế ghép. Camera cấp số liệu cho EKF nên ghi rõ nguồn tham chiếu khi báo sai số.

## 5. GUI sau khi runner và logger đã nghiệm thu

Tái sử dụng paper_dashboard.py cho đồ thị. GUI chọn ca, tải, profile, lượt; hiển thị đường dẫn log, trạng thái link/EKF và bộ điều khiển đang giữ quyền phát lệnh. Xây các thao tác Kiểm tra → Bắt đầu ghi → Arm → Chạy ca → Dừng và chốt log. Nút dừng luôn trực tiếp gọi cùng đường dừng đã test của runner; yêu cầu nghiệm thu cơ chế dừng tại xe và ngắt động lực vật lý độc lập. Nếu logger lỗi, nguồn pose cũ hoặc có controller thứ hai thì khóa Start. Nghiệm thu trước bằng replay và cố tình làm mất từng đầu vào. GUI chạy ca thật là giai đoạn sau.

**Phân công.** Codex chịu trách nhiệm tích hợp, test, hồ sơ phiên bản và quyết định sẵn sàng. Claude phản biện độc lập, đối chiếu định lý, bằng chứng dừng và thiết kế đối chứng. DeepSeek phụ trách peer ESP, fixture UART, dữ liệu thô và sao lưu. Antigravity rà bản mã, SOP cũ, logger và dashboard, lập đối chiếu yêu cầu thầy với file nguồn. Người vận hành xác nhận bo/backup trước mỗi lần flash và duyệt đúng ca trước khi cho xe chuyển động.
