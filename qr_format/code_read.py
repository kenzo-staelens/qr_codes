import numpy as np
from helpers import find_in_csv
from .analyzer import Analyzer
from .ecc import ErrorCorrector
from bitarray import bitarray
from bitarray.util import ba2int

from .code_base import QrCodeBase


class QrCodeReader(QrCodeBase):
    def __init__(self, source_qr):
        version = (len(source_qr)-21)//4 + 1
        super().__init__('L',0, version, None)
        self.create_blank(False)
        self.code: np.ndarray = source_qr

    def _read_raw(self):
        result = []
        data_idx = 0
        for row, col in self.get_position():
            if self.placement_mask[row][col] == 0:
                item = self.code[row][col]
                result.append(int(item))
                data_idx += 1
        return result

    def _read_format(self):
        start_tail = self.size - 8
        part_1 = self.code[8, 0:6].tolist()
        part_2 = [int(self.code[8, 7])]
        part_3 = self.code[8, start_tail:].tolist()
        format_info = ''.join(str(x) for x in part_1 + part_2+ part_3)
        line = find_in_csv('static_data/format_information.csv', ['bits'], [format_info])
        self.ecc_level = line[0]
        self.mask = int(line[1])

    def decode(self):
        self._read_format()
        self.apply_mask()
        raw = self._read_raw()
        encoder, length_bits, data, ecc_data = Analyzer().find_decode_meta(raw, self.version, self.ecc_level)
        self.encoder = encoder
        ECC = ErrorCorrector(self.version, self.ecc_level)
        data  = ECC.decode(data, ecc_data)
        n, data =  ba2int(bitarray(data[:length_bits])), data[length_bits:]
        return self.encoder.decode_n(data, n)

