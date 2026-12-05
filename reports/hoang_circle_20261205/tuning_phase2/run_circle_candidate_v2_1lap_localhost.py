"""Repeat approved V4 Circle with visible camera and dashboard; finite cleanup."""
import datetime
import glob
import hashlib
import json
import os
from pathlib import Path
import shlex
import signal
import subprocess
import sys
import time

import argparse
parser=argparse.ArgumentParser(description='Prepared candidate test; requires exact operator gain/run approval before execution.')
parser.add_argument('--operator-confirmed', required=True)
approval=parser.parse_args()
if not approval.operator_confirmed.strip(): parser.error('Explicit operator confirmation required')

if os.getenv('ROS_LOCALHOST_ONLY') != '1':
    raise SystemExit('This retry requires ROS_LOCALHOST_ONLY=1')

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
BIN = Path('/home/hoang/Paper2/BSMC-Q2-Research/build/ros2_hoang_candidate_v2/install/amr_control/lib/amr_control')
SOURCE = Path('/home/hoang/Paper2/BSMC-Q2-Research/build/ros2_hoang_candidate_v2/src/amr_control/amr_control')
run = Path.home()/'exp_logs'/(datetime.datetime.now().strftime('%Y%m%d_%H%M%S')+'_circle_N_candidate_v2_gui_1lap_localhost')
run.mkdir(parents=True, exist_ok=False)
env = os.environ.copy()
for line in (HERE/'.env').read_text().splitlines():
    key, value = line.split('=', 1)
    env[key] = shlex.split(value)[0]
env['ROS_LOG_DIR'] = str(run/'ros_logs')
env['OPENCV_LOG_LEVEL'] = 'SILENT'
env['MPLCONFIGDIR']=str(HERE/'matplotlib_cache')
manifest = dict(status='preflight', motion_spec=dict(radius_m=1.0,v_ref_mps=0.108,w_ref_rad_s=0.108,laps=1,maximum_armed_s=62.2,profile='circle_hoang_nominal_v2'),
                limits=dict(v_max=0.22,w_max=0.80),
                operator_authorization=approval.operator_confirmed,
                source_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in SOURCE.glob('*.py')},
                backup_status='No writable offline backup mounted; local raw logs retained with SHA-256.')
manifest['calibration_path']='/home/hoang/Paper1/Paper1-main/floor_homography.yaml'
manifest['calibration_sha256']=hashlib.sha256(Path(manifest['calibration_path']).read_bytes()).hexdigest()
manifest['ros_network_scope']={'ROS_LOCALHOST_ONLY':os.getenv('ROS_LOCALHOST_ONLY')}
manifest['retry_of_no_motion_attempt']='20261205_123829_circle_N_candidate_v2_gui_1lap'
manifest['gain_change']=True
manifest['gain_delta']={'k1':[0.35,0.32],'k2':[6.0,10.0],'k3':[2.0,2.8]}
manifest['payload_removal_requires_operator_confirmation']=True
manifest['configuration']='N_candidate_v2'
manifest['payload_mass_kg_nominal']=0.0
manifest['payload_offset_x_m']=0.0
manifest['payload_offset_y_m']=0.0
manifest['total_mass_kg_nominal']=None
manifest['mass_measured_this_session']=False
manifest['visible_camera']=True
manifest['visible_dashboard']=True
manifest['supervisor_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
manifest['pilot_sha256']=hashlib.sha256((HERE/'circle_pilot_candidate_v2_local.py').read_bytes()).hexdigest()
(run/'session_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
children=[]
handles=[]
probe=None
executor=None
gate=None

def launch(name,args,camera=False):
    out=subprocess.DEVNULL if camera else open(run/(name+'.log'),'wb')
    if not camera: handles.append(out)
    p=subprocess.Popen([str(BIN/name),*args],env=env,stdout=out,stderr=subprocess.STDOUT,start_new_session=True)
    children.append(p)
    return p

def stop(p):
    if p is None or p.poll() is not None: return
    p.send_signal(signal.SIGINT)
    try: p.wait(timeout=4)
    except subprocess.TimeoutExpired:
        p.terminate()
        try: p.wait(timeout=2)
        except subprocess.TimeoutExpired:
            p.kill(); p.wait()

try:
    import rclpy
    from rclpy.node import Node
    from nav_msgs.msg import Odometry
    from std_msgs.msg import Float32MultiArray
    rclpy.init()
    probe=Node('hoang_static_preflight')
    state={}
    def update(key,msg): state[key]=(time.monotonic(),msg)
    probe.create_subscription(Odometry,'/odom_camera',lambda m:update('camera',m),10)
    probe.create_subscription(Odometry,'/odometry/filtered',lambda m:update('ekf',m),10)
    probe.create_subscription(Float32MultiArray,'/robot_state',lambda m:update('robot',m),10)
    until=time.monotonic()+2
    while time.monotonic()<until: rclpy.spin_once(probe,timeout_sec=0.05)
    if probe.count_publishers('/cmd_vel'):
        raise RuntimeError('existing_cmd_vel_publisher')
    active=set(probe.get_node_names())
    if active & {'pose_estimation_publisher','robot_serial_bridge','state_bridge_node','custom_ekf_node'}:
        raise RuntimeError('existing_sensor_stack')
    ports=glob.glob('/dev/serial/by-id/*CP2102*')
    if len(ports)!=1: raise RuntimeError('serial_port_not_unique')
    launch('camera_node',['--ros-args','-p','display_enabled:=true','-p','display_resize:=true','-p','display_width:=900','-p','display_height:=506','-p',
           'yaml_path:='+str(run/'initial_camera_pose.yaml'),'-p',
           'floor_homography_path:='+'/home/hoang/Paper1/Paper1-main/floor_homography.yaml'],camera=True)
    launch('paper_dashboard',['--ros-args','-p','camera_topic:=/odom_camera','-p','camera_path_point:=base_link','-p','cmd_topic:=/cmd_vel'])
    launch('state_bridge',[])
    launch('custom_ekf_node',['--ros-args','--params-file',str(SOURCE.parent/'config/custom_ekf.yaml')])
    launch('robot_serial_bridge',['--ros-args','-p','port:='+ports[0],'-p',
           'max_linear_cmd:=0.22','-p','max_angular_cmd:=0.80'])
    until=time.monotonic()+25
    ready_since=None
    while time.monotonic()<until:
        rclpy.spin_once(probe,timeout_sec=0.04)
        if any(p.poll() is not None for p in children): raise RuntimeError('sensor_process_exited')
        now=time.monotonic()
        fresh=all(k in state and now-state[k][0]<0.2 for k in ['camera','ekf','robot'])
        zero=fresh and len(state['robot'][1].data)>=2 and all(v==0 for v in state['robot'][1].data[:2])
        if zero and probe.count_publishers('/cmd_vel')==0:
            if ready_since is None: ready_since=now
            if now-ready_since>2: break
        else: ready_since=None
    else: raise RuntimeError('static_preflight_not_ready')
    # Both requested GUI windows must be mapped before arming any controller.
    import re
    expected={'AprilTag Navigation Monitor','BSMC Paper Dashboard'}
    deadline=time.monotonic()+10
    visible={}
    while time.monotonic()<deadline:
        rclpy.spin_once(probe,timeout_sec=0.04)
        if any(p.poll() is not None for p in children): raise RuntimeError('gui_or_sensor_process_exited')
        tree=subprocess.run(['xwininfo','-root','-tree'],capture_output=True,text=True,timeout=3)
        for line in tree.stdout.splitlines():
            for title in expected:
                if '"'+title+'"' in line:
                    match=re.search(r'0x[0-9a-fA-F]+',line)
                    if match:
                        state_window=subprocess.run(['xwininfo','-id',match.group(0)],capture_output=True,text=True,timeout=3)
                        if 'Map State: IsViewable' in state_window.stdout: visible[title]=match.group(0)
        if set(visible)==expected: break
    if set(visible)!=expected: raise RuntimeError('requested_gui_windows_not_visible')
    # Arrange camera and plots side by side on the operator desktop.
    import ctypes,ctypes.util
    xlib=ctypes.CDLL(ctypes.util.find_library('X11'))
    xlib.XOpenDisplay.argtypes=[ctypes.c_char_p]; xlib.XOpenDisplay.restype=ctypes.c_void_p
    xlib.XMoveResizeWindow.argtypes=[ctypes.c_void_p,ctypes.c_ulong,ctypes.c_int,ctypes.c_int,ctypes.c_uint,ctypes.c_uint]
    xlib.XFlush.argtypes=[ctypes.c_void_p]; xlib.XCloseDisplay.argtypes=[ctypes.c_void_p]
    display=xlib.XOpenDisplay(None)
    if not display: raise RuntimeError('desktop_display_unavailable')
    xlib.XMoveResizeWindow(display,int(visible['AprilTag Navigation Monitor'],16),5,35,900,570)
    xlib.XMoveResizeWindow(display,int(visible['BSMC Paper Dashboard'],16),920,35,990,980)
    xlib.XFlush(display); xlib.XCloseDisplay(display)
    manifest['gui_windows_verified_visible']=sorted(visible)
    import math
    pose=state['camera'][1].pose.pose
    q=pose.orientation
    yaw=math.atan2(2*(q.w*q.z+q.x*q.y),1-2*(q.y*q.y+q.z*q.z))
    yaw_error=math.atan2(math.sin(yaw-math.pi/2),math.cos(yaw-math.pi/2))
    manifest['preflight_home']=dict(x=pose.position.x,y=pose.position.y,yaw_deg=math.degrees(yaw))
    if abs(pose.position.x-1.0)>0.05 or abs(pose.position.y)>0.05 or abs(yaw_error)>math.radians(5):
        raise RuntimeError('home_not_restored_before_repeat')
    manifest['preflight']='fresh_camera_ekf_telemetry_zero_rpm_no_cmd_publisher'
    print(json.dumps(dict(stage='preflight_pass',run_dir=str(run))),flush=True)
    probe.destroy_node(); probe=None
    rclpy.shutdown()
    log=open(run/'circle_supervisor.log','wb'); handles.append(log)
    gate=subprocess.Popen([sys.executable,str(HERE/'circle_pilot_candidate_v2_local.py'),
        '--profile','circle_hoang_nominal_v2','--duration-s','62.2',
        '--run-id','circle_N_candidate_v2_gui_1lap_localhost','--log-root',str(run/'circle'),
        '--operator-confirmed',approval.operator_confirmed],
        env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
    deadline=time.monotonic()+90
    while gate.poll() is None and time.monotonic()<deadline:
        if any(p.poll() is not None for p in children):
            stop(gate); raise RuntimeError('sensor_process_exited_during_gate')
        time.sleep(0.1)
    if gate.poll() is None:
        stop(gate); raise RuntimeError('gate_deadline')
    manifests=list((run/'circle').glob('*/manifest.json'))
    manifest['gate_returncode']=gate.returncode
    if len(manifests)!=1: raise RuntimeError('gate_manifest_missing')
    manifest['circle_result']=json.loads(manifests[0].read_text())
    manifest['status']='finished' if gate.returncode==0 else 'circle_aborted'
except BaseException as exc:
    manifest['status']='aborted'
    manifest['error_type']=type(exc).__name__
    # Only controlled error labels are safe to expose; no connection exception text.
    if isinstance(exc,RuntimeError): manifest['reason']=str(exc)
finally:
    stop(gate)
    # Remove all command publishers first; leave the bridge alive for its STOP watchdog.
    time.sleep(0.5)
    for p in reversed(children): stop(p)
    for h in handles: h.close()
    if probe is not None: probe.destroy_node()
    try:
        if rclpy.ok(): rclpy.shutdown()
    except NameError: pass
    # An independent STOP-only check after stack cleanup confirms zero telemetry.
    try:
        import serial
        ports=glob.glob('/dev/serial/by-id/*CP2102*')
        if len(ports)!=1: raise RuntimeError('serial_port_not_unique')
        with serial.Serial(ports[0],115200,timeout=0.1,exclusive=True) as port:
            port.write(b'STOP\r\n'); port.flush()
            zero_streak=0; count=0; last=None; until=time.monotonic()+4
            while time.monotonic()<until:
                fields=port.readline().decode('utf-8',errors='ignore').strip().split(',')
                if not fields or fields[0]!='DATA': continue
                try:
                    pair=[float(v) for v in (fields[1:3] if len(fields)==4 else fields[3:5])]
                    if len(pair)!=2: continue
                except ValueError: continue
                count+=1; last=pair
                zero_streak=zero_streak+1 if pair==[0,0] else 0
            manifest['final_stop_check']=dict(samples=count,last_rpm_x10=last,zero_confirmed=zero_streak>=5)
    except Exception as exc:
        manifest['final_stop_check']=dict(zero_confirmed=False,error_type=type(exc).__name__)
    (run/'session_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    files=sorted(p for p in run.rglob('*') if p.is_file() and p.name!='SHA256SUMS_ALL.txt')
    sums=''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p.relative_to(run))+'\n' for p in files)
    (run/'SHA256SUMS_ALL.txt').write_text(sums)
    for p in files+[run/'SHA256SUMS_ALL.txt']: p.chmod(0o444)
    print(json.dumps(dict(run_dir=str(run),status=manifest['status'],reason=manifest.get('reason'),circle_result=manifest.get('circle_result'),final_stop_check=manifest.get('final_stop_check'))),flush=True)
