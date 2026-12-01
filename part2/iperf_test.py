import os

import parser

TRANSFER_MIN = float(os.environ.get('TRANSFER_MIN', 2))
BITRATE_MIN = float(os.environ.get('BITRATE_MIN', 20))


class TestSuite:

    def test_iperf3_client_connection(self, client):
        output, error = client
        assert not error, f'Клієнт повернув помилку: {error}'

        intervals = parser.parser(output)
        assert intervals, 'У виводі iperf3 не знайдено жодного інтервалу'

        for value in intervals:
            print(value)
            assert value['Transfer'] > TRANSFER_MIN, (
                f"Інтервал {value['Interval']}: Transfer {value['Transfer']} MBytes <= {TRANSFER_MIN}")
            assert value['Bitrate'] > BITRATE_MIN, (
                f"Інтервал {value['Interval']}: Bitrate {value['Bitrate']} Mbits/sec <= {BITRATE_MIN}")
