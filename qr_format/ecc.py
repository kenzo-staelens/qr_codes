import reedsolo
from helpers import find_in_csv
from typing import NamedTuple
from bitarray import bitarray
from bitarray.util import ba2int, int2ba


class ECCGroup(NamedTuple):
    data_codewords: list[int]
    ecc_codewords: list[int]

class ErrorCorrector:
    def __init__(self, version: int, level: str):
        # version,ecc_type,codewords,ecc_per_block,num_blocks_groups_1,num_codewords_group_1_block,num_blocks_groups_2,num_codewords_group_2_block,remainder
        self.version = version
        self.level = level
        self.info_line = find_in_csv(
            "static_data/ecc_info.csv",
            ["version", "ecc_type"],
            [str(self.version), self.level]
        )
        self.ecc_codeblocks = int(self.info_line[3])
        self.remainder = int(self.info_line[8])
    
    @property
    def chunk_info(self):
        chunk_data = tuple(int(x) for x in self.info_line[4:8])
        res = []
        for _ in range(chunk_data[0]):
            res.append((1,chunk_data[1]))
        for _ in range(chunk_data[2]):
            res.append((2,chunk_data[3]))
        return res
    
    def error_correct_data(self, data: bitarray) -> list[ECCGroup]:
        chunked = [ba2int(data[i:i+8]) for i in range(0, len(data), 8)]

        ecc_blocks = []
        codec = reedsolo.RSCodec(self.ecc_codeblocks)
        skip = 0
        for group, codewords in self.chunk_info:
            corrected = codec.encode(chunked[skip:skip+codewords])
            skip += codewords
            corrected_int = [int(x) for x in corrected]
            grp = ECCGroup(
                corrected_int[:codewords],
                corrected_int[codewords:]
            )
            ecc_blocks.append(grp)
        return ecc_blocks

    def detect_errors(self, ecc_group: ECCGroup) -> ECCGroup:
        codec = reedsolo.RSCodec(self.ecc_codeblocks)
        decoded, _, __ = codec.decode(ecc_group.data_codewords + ecc_group.ecc_codewords)
        for i, byte in enumerate(decoded):
            ecc_group.data_codewords[i] = byte
        return ecc_group

    def _interleave(self, groups: list[ECCGroup], field: str):
        max_idx = max(len(getattr(group, field)) for group in groups)
        interleaved = []
        for i in range(max_idx):
            for group in groups:
                if len(getattr(group, field))<=i:
                    continue
                interleaved.append(getattr(group, field)[i])
        return interleaved
    
    def _uninterleave(self, data_codewords, ecc_codewords):
        eccgroups: list[ECCGroup] = []
        for group, codewords in self.chunk_info:
            eccgroups.append(ECCGroup(
                [0]*codewords,
                [0]*self.ecc_codeblocks,
            ))
        # uninterleave
        group = 0
        idx = 0
        while data_codewords:
            if idx<len(eccgroups[group].data_codewords):
                codeword, data_codewords = ba2int(bitarray(data_codewords[:8])), data_codewords[8:]
                eccgroups[group].data_codewords[idx] = codeword
            group += 1
            if group==len(eccgroups):
                group = 0
                idx+=1
        group = 0
        idx = 0
        while ecc_codewords:
            if idx<len(eccgroups[group].ecc_codewords):
                codeword, ecc_codewords = ba2int(bitarray(ecc_codewords[:8])), ecc_codewords[8:]
                eccgroups[group].ecc_codewords[idx] = codeword
            group += 1
            if group==len(eccgroups):
                group = 0
                idx+=1
        return eccgroups

    def _flatten_ecc_groups(self, eccgroups):
        data_out, ecc_out = [], []
        for grp in eccgroups:
            for data in grp.data_codewords:
                data_out += int2ba(data,8).tolist()
            for ecc in grp.ecc_codewords:
                ecc_out += int2ba(ecc,8).tolist()
        return data_out, ecc_out

    def encode(self, data: bitarray):
        corrected = self.error_correct_data(data)
        interleaved_data = self._interleave(corrected, 'data_codewords')
        interleaved_correction = self._interleave(corrected, 'ecc_codewords')
        res = bitarray()
        for item in interleaved_data + interleaved_correction:
            res += int2ba(item, 8)
        if self.remainder:
            res += int2ba(0, self.remainder)
        return res

    def decode(self, datastream: list[int], ecc_stream: list[int]):
        # cannot just use [:-remainder] as remainder may be 0
        ecc_data_length = len(ecc_stream)-self.remainder
        eccgroups = self._uninterleave(datastream, ecc_stream[:ecc_data_length])
        self.detect_errors(eccgroups[0])
        datastream, ecc_stream = self._flatten_ecc_groups(eccgroups)
        return datastream[4:]  # strip the indicator here