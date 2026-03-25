from .encoder import Encoder
from bitarray import bitarray
from bitarray.util import int2ba, ba2int

class NumericEncoder(Encoder):
    indicator = 1

    @classmethod
    def can_encode(cls, data: str) -> bool:
        return data.isnumeric()
    
    def _encode_data(self, data):
        res = bitarray()
        for i in range(3, len(data)+1, 3):
            v = int(data[i-3:i])
            res += int2ba(v, 10)
        leftover = len(data)%3
        if not leftover:
            return res
        v = int(data[-leftover:])
        res += int2ba(v, 3*leftover+1)
        return res
    
    @classmethod
    def decode_n(cls, data, n):
        data = bitarray(data)
        res = ''
        while n>0:
            if n>=3:
                chunk, data = data[:10], data[10:]
                res+= str(ba2int(chunk))
            else:
                bits = n*3+1
                chunk, data = data[:bits], data[bits:]
                res+= str(ba2int(chunk))
                break
            n -= 3
        return res
