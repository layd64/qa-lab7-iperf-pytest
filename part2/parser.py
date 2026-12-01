import re

REGEXP = re.compile(
    r'\[\s*\d+\]\s+(?P<interval>\d+\.\d+-\d+\.\d+)\s+sec\s+'
    r'(?P<transfer>[\d.]+)\s+(?P<t_unit>[KMG]?)Bytes\s+'
    r'(?P<bitrate>[\d.]+)\s+(?P<b_unit>[KMG]?)bits/sec\s+'
    r'(?P<retr>\d+)\s+(?P<cwnd>[\d.]+)\s+(?P<c_unit>[KMG]?)Bytes'
)
KEYS = ('Interval', 'Transfer', 'Bitrate', 'Retr', 'Cwnd')
BYTES_TO_MB = {'': 1 / 1024 ** 2, 'K': 1 / 1024, 'M': 1, 'G': 1024}
BITS_TO_MBIT = {'': 1e-6, 'K': 1e-3, 'M': 1, 'G': 1e3}


def parser(output):
    result = []
    for m in REGEXP.finditer(output):
        values = (
            m['interval'],
            round(float(m['transfer']) * BYTES_TO_MB[m['t_unit']], 2),
            round(float(m['bitrate']) * BITS_TO_MBIT[m['b_unit']], 2),
            float(m['retr']),
            round(float(m['cwnd']) * BYTES_TO_MB[m['c_unit']] * 1024, 2),
        )
        result.append(dict(zip(KEYS, values)))
    return result
