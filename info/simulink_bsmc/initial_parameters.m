% Thông số robot
r = 0.063/2;   % bán kính bánh (m)
b = 0.17/2;   % nửa khoảng cách 2 bánh (m)

% Quỹ đạo tròn
R = 0.5;
W = 0.25;
VD = R * W;

% Điều kiện ban đầu
x0 = 0.0;
y0 = 0.0;
theta0 = 0.0;

% BSMC gains
k1   = 6.0;
k2   = 12.0;
Ks1  = 0.04;
Ks2  = 0.08;
phi1 = 0.3;
phi2 = 0.4;
c = 9.5;
MAX_V = 0.5;
MAX_W = 4.0;

% Motor dynamics 
Km = 1.0;    % hệ số khuếch đại motor
Tm = 0.08;   % hằng số thời gian motor (s)