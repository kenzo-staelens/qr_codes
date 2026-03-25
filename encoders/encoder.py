from abc import ABC, abstractmethod
from bitarray import bitarray
from bitarray.util import int2ba

from typing import NamedTuple

PAD_BYTES_TPL = [1,1,1,0,1,1,0,0,0,0,0,1,0,0,0,1]

class MetaData(NamedTuple):
    version: int
    ecc_level: str
    encoding_indicator: int
    max_characters: int
    count_indicator_size: int
    codewords: int

class Encoder(ABC):
    indicator: int = 0

    def __init__(self, meta: MetaData):
        self.length_indicator_size = meta.count_indicator_size
        self.codewords = meta.codewords

    def _encode_meta(self, data_len):
        indicator = int2ba(self.indicator, 4)
        length = int2ba(data_len, self.length_indicator_size)
        return indicator + length

    @abstractmethod
    def _encode_data(self, data):
        pass

    def pad_data(self, unpadded):
        full_len = self.codewords*8
        # terminator max 4 zeroes
        terminator_size = min(full_len - len(unpadded), 4)
        res = unpadded + int2ba(0, terminator_size)
        # multiple of 8
        if full_len > len(res) and (pad_8 := (len(res) % 8)) != 0:
            res += int2ba(0)*(8-pad_8)
        # pad until_end
        pad_overflow = PAD_BYTES_TPL*((full_len-len(res))//8 + 1)
        pad_bytes = bitarray(pad_overflow[:full_len-len(res)])
        res += pad_bytes
        return res

    def encode(self, data):
        enc_meta = self._encode_meta(len(data))
        enc_data = self._encode_data(data)
        return self.pad_data(enc_meta+enc_data)

    @classmethod
    @abstractmethod
    def can_encode(cls, data) -> bool:
        ...
    
    @classmethod
    @abstractmethod
    def decode_n(cls, data, n) -> str:
        ...