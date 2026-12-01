import re
import subprocess
import sys

server_ip = '127.0.0.1'

TRANSFER_MIN = 2
BITRATE_MIN = 20

REGEXP = re.compile(
    r'\[\s*\d+\]\s+(?P<interval>\d+\.\d+-\d+\.\d+)\s+sec\s+'
    r'(?P<transfer>[\d.]+)\s+(?P<t_unit>[KMG]?)Bytes\s+'
    r'(?P<bitrate>[\d.]+)\s+(?P<b_unit>[KMG]?)bits/sec\s+'
    r'(?P<retr>\d+)\s+(?P<cwnd>[\d.]+)\s+(?P<c_unit>[KMG]?)Bytes'
)
BYTES_TO_MB = {'': 1 / 1024 ** 2, 'K': 1 / 1024, 'M': 1, 'G': 1024}
BITS_TO_MBIT = {'': 1e-6, 'K': 1e-3, 'M': 1, 'G': 1e3}


def client(server_ip, bitrate='50M', duration=10):
    process = subprocess.Popen(
        ['iperf3', '-c', server_ip, '-i', '1', '-t', str(duration), '-b', bitrate],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )
    output, error = process.communicate()
    return output, error


def parser(output):
    result = []
    for m in REGEXP.finditer(output):
        result.append({
            'Interval': m['interval'],
            'Transfer': round(float(m['transfer']) * BYTES_TO_MB[m['t_unit']], 2),
            'Bitrate': round(float(m['bitrate']) * BITS_TO_MBIT[m['b_unit']], 2),
            'Retr': float(m['retr']),
            'Cwnd': round(float(m['cwnd']) * BYTES_TO_MB[m['c_unit']] * 1024, 2),
        })
    return result


if __name__ == '__main__':
    bitrate = sys.argv[1] if len(sys.argv) > 1 else '50M'
    result, error = client(server_ip, bitrate)
    if error:
        print('ПОМИЛКА:', error.strip())
        print('TEST FAILED')
        sys.exit(1)
    result_list = parser(result)
    print(f'Отримано інтервалів: {len(result_list)}')
    print(f'Інтервали, де Transfer > {TRANSFER_MIN} MBytes та Bitrate > {BITRATE_MIN} Mbits/sec:')
    passed = []
    for value in result_list:
        if value['Transfer'] > TRANSFER_MIN and value['Bitrate'] > BITRATE_MIN:
            print(value)
            passed.append(value)
    if result_list and len(passed) == len(result_list):
        print('TEST PASSED')
    else:
        print(f'TEST FAILED: умову виконують {len(passed)} з {len(result_list)} інтервалів')
        sys.exit(1)
