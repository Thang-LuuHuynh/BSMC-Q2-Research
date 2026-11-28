import threading
from unittest.mock import patch

from amr_control.robot_serial_bridge import RobotSerialBridge


class FakeSerial:
    def __init__(self):
        self.is_open = True
        self.writes = []

    def write(self, payload):
        self.writes.append(payload)


class FakePublisher:
    def __init__(self):
        self.messages = []

    def publish(self, message):
        self.messages.append(message)


def test_write_stop_sends_stm32_stop_and_publishes_zero_command():
    bridge = RobotSerialBridge.__new__(RobotSerialBridge)
    bridge.ser = FakeSerial()
    bridge._serial_lock = threading.Lock()
    bridge.robot_cmd_pub = FakePublisher()

    with patch("amr_control.robot_serial_bridge.rclpy.ok", return_value=True):
        assert bridge.write_stop()

    assert bridge.ser.writes == [b"STOP\r\n"]
    assert len(bridge.robot_cmd_pub.messages) == 1
    assert bridge.robot_cmd_pub.messages[0].linear.x == 0.0
    assert bridge.robot_cmd_pub.messages[0].angular.z == 0.0
