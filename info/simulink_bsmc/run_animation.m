s.t     = out.tout;
s.x     = out.traj_log(:,1);
s.y     = out.traj_log(:,2);
s.theta = out.traj_log(:,3);
s.xd    = out.traj_log(:,4);
s.yd    = out.traj_log(:,5);

% Animation
animate_robot(s);

% Error  
figure;
plot(out.error_log.Time, out.error_log.Data);
grid on;
legend('e1','e2','eth');
xlabel('Time (s)');
ylabel('Error');
title('Tracking Errors');

% Command 
figure;
plot(out.cmd_log.Time, out.cmd_log.Data);
grid on;
legend('vc','wc');
xlabel('Time (s)');
ylabel('Command');
title('Control Commands');