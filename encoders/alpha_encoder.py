from .encoder import Encoder
from bitarray import bitarray
from bitarray.util import int2ba, ba2int

ENCODABLE = [
    '0', '1', '2', '3', '4', '5', '6', '7', '8', '9',
    'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J',
    'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T',
    'U', 'V', 'W', 'X', 'Y', 'Z', ' ', '$', '%', '*',
    '+', '-', '.', '/', ':', 
]


class AlphaEncoder(Encoder):
    indicator = 2
    
    @classmethod
    def can_encode(cls, data) -> bool:
        return len(set(data) - set(ENCODABLE)) == 0
    
    def _encode_data(self, data):
        res = bitarray()
        for i in range(1, len(data), 2):
            a,b = ENCODABLE.index(data[i-1]), ENCODABLE.index(data[i])
            v = a*45 + b
            res += int2ba(v, 11)
        if len(data)%2 == 1:
            res += int2ba(ENCODABLE.index(data[-1]),6)
        return res

    @classmethod
    def decode_n(cls, data, n):
        data = bitarray(data)
        res = ''
        while n>0:
            if n>=2:
                chunk, data = data[:11], data[11:]
                a, b = divmod(ba2int(chunk), 45)
                res += ENCODABLE[a] + ENCODABLE[b]
            else:
                idx = ba2int(data[:6])
                res += ENCODABLE[idx]
                break
            n-=2
        return res