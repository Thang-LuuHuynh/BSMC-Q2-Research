"""Draw the two-level hardware architecture requested in the supervisor notes."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/pydeps'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch

def build_architecture(directory):
    plt.rcParams.update({'font.family':'serif','font.serif':['Times New Roman'],
                         'pdf.fonttype':42,'font.size':8})
    fig, ax = plt.subplots(figsize=(3.45, 3.0))
    ax.set(xlim=(0,10), ylim=(0,9.0)); ax.axis('off')
    def box(x,y,w,h,label,fill='#ffffff',edge='#425563',size=8):
        ax.add_patch(Rectangle((x,y),w,h,facecolor=fill,edgecolor=edge,lw=.8))
        ax.text(x+w/2,y+h/2,label,ha='center',va='center',fontsize=size)
    ax.add_patch(Rectangle((.1,5.9),9.8,2.9,facecolor='#edf4fc',edgecolor='#35618a',lw=1))
    ax.text(.4,8.45,'HIGH-LEVEL SYSTEM',weight='bold',color='#244c73',fontsize=8)
    box(.4,6.25,4.4,1.65,'PC host / ROS 2\nTrajectory tracking\nEKF localization')
    box(6.1,6.25,3.4,1.65,'Overhead camera\nAprilTag pose')
    ax.add_patch(FancyArrowPatch((6.1,7.05),(4.8,7.05),arrowstyle='->',mutation_scale=9,lw=.8))
    ax.text(5.45,7.45,'pose',ha='center',fontsize=7)
    box(.4,3.9,4.4,1.0,'ESP32 pair / ESP-NOW','#f4f4f4')
    ax.add_patch(Rectangle((.1,.15),9.8,2.75,facecolor='#edf7f1',edgecolor='#367458',lw=1))
    ax.text(5.2,2.55,'LOW-LEVEL SYSTEM',weight='bold',color='#2c6249',fontsize=8)
    box(.4,.55,4.4,1.45,'STM32F411\nWheel-speed PID')
    box(6.1,.55,3.4,1.45,'Motors\nEncoders')
    for y1,y2 in [(6.25,4.9),(3.9,2.0)]:
        ax.add_patch(FancyArrowPatch((2.6,y1),(2.6,y2),arrowstyle='<->',mutation_scale=9,lw=.8))
    ax.text(3.05,5.45,'Commands / odometry',fontsize=7,va='center')
    ax.text(3.05,3.35,'Setpoints / wheel speeds',fontsize=7,va='center')
    ax.add_patch(FancyArrowPatch((4.8,1.3),(6.1,1.3),arrowstyle='<->',mutation_scale=9,lw=.8))
    fig.subplots_adjust(left=.01,right=.99,bottom=.01,top=.99)
    directory=Path(directory)
    for ext in ['pdf','png']:
        fig.savefig(directory/('architecture.'+ext),bbox_inches='tight',pad_inches=.02,dpi=220)
    plt.close(fig)

if __name__ == '__main__':
    build_architecture(Path(__file__).resolve().parents[1]/'figures')
