"""Bench-only check: base USB plus a 3.3 V USB-UART on the rover's STM32 port."""
import argparse
import json
import os
import secrets
import time
from datetime import datetime, timezone

import serial


def expect(port, expected, deadline):
    line = bytearray()
    while time.monotonic() < deadline:
        byte = port.read(1)
        if byte == b'\n':
            if line.rstrip(b'\r') == expected:
                return True
            line.clear()
        elif byte:
            line.extend(byte)
            if len(line) > 512:
                line.clear()
    return False


def check(base, rover, log):
    # Ignore startup chatter after USB open, which can reset the base board.
    time.sleep(3)
    base.reset_input_buffer()
    rover.reset_input_buffer()
    marker = f'DATA,0,0,{secrets.randbelow(30000) + 1}'.encode()
    for direction, sender, receiver, payload in [
        ('base_to_rover', base, rover, b'STOP'),
        ('rover_to_base', rover, base, marker),
    ]:
        sender.write(payload + b'\r\n')
        sender.flush()
        passed = expect(receiver, payload, time.monotonic() + 3)
        result = dict(utc=datetime.now(timezone.utc).isoformat(), direction=direction,
                      sent=payload.decode(), matched=passed, source='isolated_bench')
        print(json.dumps(result), file=log, flush=True)
        print(direction, 'PASS' if passed else 'FAIL')
        if not passed:
            return False
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', required=True, help='USB serial of base ESP32')
    parser.add_argument('--rover-uart', required=True, help='USB-UART replacing STM32')
    parser.add_argument('--log', required=True, help='New JSONL file')
    args = parser.parse_args()
    if os.path.samefile(args.base, args.rover_uart):
        parser.error('Use two distinct serial endpoints')
    with open(args.log, 'x', encoding='utf-8') as log:
        with serial.Serial(args.base, 115200, timeout=.1, write_timeout=1, exclusive=True) as base:
            with serial.Serial(args.rover_uart, 115200, timeout=.1, write_timeout=1, exclusive=True) as rover:
                return 0 if check(base, rover, log) else 1


if __name__ == '__main__':
    raise SystemExit(main())
