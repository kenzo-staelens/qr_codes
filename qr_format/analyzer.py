from helpers import find_in_csv, get_encoder, get_metadata, get_encoder_by_indicator
from bitarray.util import ba2int
from bitarray import bitarray

class Analyzer:
    def __init__(self):
        pass

    def analyze(self, data, ecc_level):
        encoder_cls = get_encoder(data)
        meta = get_metadata(ecc_level, encoder_cls.indicator, len(data))
        return meta, encoder_cls(meta)

    def find_decode_meta(self, datastream: list[int], version, ecc_level):
        indicator = datastream[:4]
        indicator = ba2int(bitarray(indicator), False)
        encoder = get_encoder_by_indicator(indicator)
        line = find_in_csv(
            'static_data/encoding_data.csv',
            ['version','level','indicator'],
            [version, ecc_level, indicator]
        )
        lenght_bits = int(line[4])
        data_length = int(line[5])*8
        data, ecc = datastream[:data_length], datastream[data_length:]
        return encoder, lenght_bits, data, ecc