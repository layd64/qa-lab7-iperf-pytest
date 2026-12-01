import json
import os
import subprocess
import time
from datetime import datetime
from pathlib import Path

import paramiko
import pytest

import parser

server_ip = os.environ.get('IPERF_SERVER_IP', '127.0.0.1')
username = os.environ.get('SSH_USER', os.environ.get('USER'))
password = os.environ.get('SSH_PASSWORD', '')

SERVER_PORT = 5201
CLIENT_PORT = int(os.environ.get('IPERF_CLIENT_PORT', SERVER_PORT))
BITRATE = os.environ.get('IPERF_BITRATE', '50M')
DURATION = int(os.environ.get('IPERF_TIME', 10))

RESULTS_DIR = Path(__file__).parent / 'results'


def run_ssh(ssh, command):
    _, stdout, stderr = ssh.exec_command(command)
    status = stdout.channel.recv_exit_status()
    return status, stderr.read().decode().strip()


@pytest.fixture(scope='function')
def server():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(server_ip, username=username, password=password)

    run_ssh(ssh, 'pkill -x iperf3')
    status, error = run_ssh(ssh, f'iperf3 -s -D -1 -p {SERVER_PORT}')
    if status != 0 and not error:
        error = f'iperf3-сервер завершився з кодом {status}'
    time.sleep(1)

    yield error

    run_ssh(ssh, 'pkill -x iperf3')
    ssh.close()


@pytest.fixture(scope='function')
def client(server):
    command = ['iperf3', '-c', server_ip, '-p', str(CLIENT_PORT), '-i', '1',
               '-t', str(DURATION), '-b', BITRATE]
    result = subprocess.run(command, capture_output=True, text=True, timeout=DURATION + 30)
    error = '\n'.join(e for e in (server, result.stderr.strip()) if e)

    RESULTS_DIR.mkdir(exist_ok=True)
    name = f"iperf_{datetime.now():%Y%m%d_%H%M%S}_b{BITRATE}_p{CLIENT_PORT}"
    (RESULTS_DIR / f'{name}.txt').write_text(
        f"$ {' '.join(command)}\n\n{result.stdout}\nSTDERR:\n{error}\n", encoding='utf-8')
    (RESULTS_DIR / f'{name}.json').write_text(
        json.dumps(parser.parser(result.stdout), indent=2, ensure_ascii=False), encoding='utf-8')

    return result.stdout, error
