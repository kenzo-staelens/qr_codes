from .ecc import ErrorCorrector
from .analyzer import Analyzer
from .code_base import QrCodeBase

class QrCodeWriter(QrCodeBase):
    def __init__(self, ecc_level: str, mask, data:str = ''):
        meta, encoder = Analyzer().analyze(data, ecc_level)
        super().__init__(ecc_level, mask, meta.version, encoder)
        self.write_data:str = data

    def apply_data(self, data):
        data_idx = 0
        for row, col in self.get_position():
            if self.placement_mask[row][col] == 0:
                item = data[data_idx]
                self.code[row][col] = item
                data_idx += 1
    
    def generate(self):
        self.create_blank(True)
        assert self.encoder is not None, 'Encoder must be set for writer'
        enc_data = self.encoder.encode(self.write_data)
        ECC = ErrorCorrector(self.version, self.ecc_level)
        ecc_data = ECC.encode(enc_data)

        self.apply_data(ecc_data)
        self.apply_mask()
        return 1-self.code