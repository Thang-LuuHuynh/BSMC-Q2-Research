function animate_robot(out)
% Thông số hình học robot
body_R        = 0.08;   % m 
wheel_R       = 0.03;   % m 
half_wheelbase = 0.10;  % m 

body_len = 2.4 * body_R;
body_wid = 1.6 * body_R;
wheel_len = 1.6 * wheel_R;
wheel_wid = 0.8 * wheel_R;

% Thân và bánh (hệ robot)
body_rect = [ -body_len/2, -body_wid/2;
           body_len/2, -body_wid/2;
           body_len/2,  body_wid/2;
          -body_len/2,  body_wid/2 ]';

wheel_rect = [ -wheel_len/2, -wheel_wid/2;
            wheel_len/2, -wheel_wid/2;
            wheel_len/2,  wheel_wid/2;
           -wheel_len/2,  wheel_wid/2 ]';

% Lấy dữ liệu 
t      = out.t(:);
x_act  = out.x(:);
y_act  = out.y(:);
th_act = out.theta(:);
xd_all = out.xd(:);
yd_all = out.yd(:);
N      = length(t);

% Giới hạn trục cố định
pad  = 0.3;
xlim_min = min([x_act; xd_all]) - pad;
xlim_max = max([x_act; xd_all]) + pad;
ylim_min = min([y_act; yd_all]) - pad;
ylim_max = max([y_act; yd_all]) + pad;

% Đảm bảo tỉ lệ bằng nhau
range = max(xlim_max - xlim_min, ylim_max - ylim_min);
xc = (xlim_min + xlim_max) / 2;
yc = (ylim_min + ylim_max) / 2;
xlim_fixed = [xc - range/2, xc + range/2];
ylim_fixed = [yc - range/2, yc + range/2];

% Tạo figure 
fig = figure('Name', 'BSMC Robot Animation', ...
         'Color', [1 1 1], ...
         'Position', [100 100 900 750]);

ax = axes('Parent', fig, ...
      'Color', [1 1 1], ...
      'XColor', [0.15 0.15 0.15], ...
      'YColor', [0.15 0.15 0.15], ...
      'GridColor', [0.75 0.75 0.75], ...
      'GridAlpha', 0.5);
hold(ax, 'on');
grid(ax, 'on');
axis(ax, 'equal');
xlim(ax, xlim_fixed);
ylim(ax, ylim_fixed);
xlabel(ax, 'X (m)', 'Color', [0.1 0.1 0.1], 'FontSize', 12);
ylabel(ax, 'Y (m)', 'Color', [0.1 0.1 0.1], 'FontSize', 12);
title(ax, 'BSMC Trajectory Tracking', 'Color', [0 0 0], 'FontSize', 14, 'FontWeight', 'bold');

% Vẽ quỹ đạo
plot(ax, xd_all, yd_all, '--', ...
 'Color', [0.85 0.45 0.0], ...
 'LineWidth', 1.5, ...
 'DisplayName', 'Desired trajectory');

% ── Khởi tạo các đối tượng đồ họa cập nhật theo thời gian ────────────
h_actual = plot(ax, NaN, NaN, '-', ...
            'Color', [0.0 0.45 0.85], ...
            'LineWidth', 1.8, ...
            'DisplayName', 'Actual trajectory');

h_body   = fill(ax, NaN, NaN, [0.2 0.55 0.95], ...
            'FaceAlpha', 0.5, ...
            'EdgeColor', [0.1 0.1 0.1], ...
            'LineWidth', 1.5);

h_wL     = fill(ax, NaN, NaN, [0.4 0.4 0.4], ...
            'EdgeColor', [0.2 0.2 0.2], 'LineWidth', 1.0);

h_wR     = fill(ax, NaN, NaN, [0.4 0.4 0.4], ...
            'EdgeColor', [0.2 0.2 0.2], 'LineWidth', 1.0);

h_dir    = plot(ax, NaN, NaN, '-', ...
            'Color', [0.9 0.1 0.1], ...
            'LineWidth', 2.5);

h_ref    = plot(ax, NaN, NaN, 'x', ...
            'Color', [0.75 0.0 0.75], ...
            'MarkerSize', 11, ...
            'LineWidth', 2.2, ...
            'DisplayName', 'Reference point');

h_dot    = plot(ax, NaN, NaN, 'o', ...
            'Color', [0.0 0.7 0.2], ...
            'MarkerFaceColor', [0.0 0.7 0.2], ...
            'MarkerSize', 6);

legend(ax, [h_actual, h_ref, ...
        plot(ax,NaN,NaN,'--','Color',[0.85 0.45 0.0],'LineWidth',1.5)], ...
   {'Actual', 'Reference point', 'Desired'}, ...
   'TextColor', [0.1 0.1 0.1], ...
   'Color', [0.97 0.97 0.97], ...
   'EdgeColor', [0.7 0.7 0.7], ...
   'Location', 'northwest', ...
   'FontSize', 10);

% Text
h_info = text(ax, xlim_fixed(1)+0.05, ylim_fixed(2)-0.05, '', ...
          'Color', [0.1 0.1 0.1], ...
          'FontSize', 10, ...
          'FontName', 'Courier', ...
          'VerticalAlignment', 'top', ...
          'BackgroundColor', [0.95 0.95 0.95]);

% FPS
dt_sim    = mean(diff(t));
fps_target = 30;
step = max(1, round(1 / (fps_target * dt_sim)));

% Animation loop
x_hist = zeros(1, N);
y_hist = zeros(1, N);

for i = 1:step:N
if ~ishandle(fig)
    break;
end

xi  = x_act(i);
yi  = y_act(i);
thi = th_act(i);
xdi = xd_all(i);
ydi = yd_all(i);

x_hist(i) = xi;
y_hist(i) = yi;

% Rotation matrix
Rb = [cos(thi) -sin(thi); sin(thi) cos(thi)];
Rw = [cos(thi+pi/2) -sin(thi+pi/2); sin(thi+pi/2) cos(thi+pi/2)];

% Thân robot
bg = Rb * body_rect + [xi; yi];
set(h_body, 'XData', bg(1,:), 'YData', bg(2,:));

% Bánh trái và phải
xL = xi - half_wheelbase*sin(thi);
yL = yi + half_wheelbase*cos(thi);
xR = xi + half_wheelbase*sin(thi);
yR = yi - half_wheelbase*cos(thi);
wLg = Rw * wheel_rect + [xL; yL];
wRg = Rw * wheel_rect + [xR; yR];
set(h_wL, 'XData', wLg(1,:), 'YData', wLg(2,:));
set(h_wR, 'XData', wRg(1,:), 'YData', wRg(2,:));

% Mũi tên hướng
head_len = 1.4 * body_R;
set(h_dir, 'XData', [xi, xi + head_len*cos(thi)], ...
           'YData', [yi, yi + head_len*sin(thi)]);

% Quỹ đạo thực tế
idx_valid = 1:i;
idx_valid = idx_valid(x_hist(idx_valid) ~= 0 | y_hist(idx_valid) ~= 0 | idx_valid == 1);
set(h_actual, 'XData', x_hist(idx_valid), 'YData', y_hist(idx_valid));

% Điểm tham chiếu
set(h_ref, 'XData', xdi, 'YData', ydi);

% Vị trí hiện tại
set(h_dot, 'XData', xi, 'YData', yi);

% Sai số
ex  = sqrt((xdi-xi)^2 + (ydi-yi)^2);
info_str = sprintf('t = %5.2f s\nx = %+.3f  xd = %+.3f\ny = %+.3f  yd = %+.3f\nErr = %.4f m', ...
                   t(i), xi, xdi, yi, ydi, ex);
set(h_info, 'String', info_str);

drawnow limitrate;
end

fprintf('Animation xong. Total time: %.2f s\n', t(end));
end