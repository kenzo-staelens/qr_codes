from .encoder import Encoder
from bitarray import bitarray
from bitarray.util import int2ba, ba2int

class ByteEncoder(Encoder):
    indicator = 4

    @classmethod
    def can_encode(cls, data: str) -> bool:
        return True

    def _encode_data(self, data: str):
        enc_data = bitarray()
        for item in data:
            enc_data += int2ba(ord(item), 8)
        return enc_data
    
    @classmethod
    def decode_n(cls, data, n) -> str:
        data = bitarray(data)
        result = ''
        for _ in range(n):
            chunk, data = data[:8], data[8:]
            result += chr(ba2int(chunk, 8))
        return result