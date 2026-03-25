import numpy as np
from helpers import find_in_csv
from bitarray import bitarray
from itertools import product
from math import floor
from encoders.encoder import Encoder

FINDER = [
    [1,1,1,1,1,1,1],
    [1,0,0,0,0,0,1],
    [1,0,1,1,1,0,1],
    [1,0,1,1,1,0,1],
    [1,0,1,1,1,0,1],
    [1,0,0,0,0,0,1],
    [1,1,1,1,1,1,1],
]

ALIGNMENT = [
    [1,1,1,1,1],
    [1,0,0,0,1],
    [1,0,1,0,1],
    [1,0,0,0,1],
    [1,1,1,1,1],
]

masks = [
    lambda row, column: (row + column) % 2 == 0,
    lambda row, column: (row) % 2 == 0,
    lambda row, column: (column) % 3 == 0,
    lambda row, column: (row + column) % 3 == 0,
    lambda row, column: ( floor(row / 2) + floor(column / 3) ) % 2 == 0,
    lambda row, column: ((row * column) % 2) + ((row * column) % 3) == 0,
    lambda row, column: ( ((row * column) % 2) + ((row * column) % 3) ) % 2 == 0,
    lambda row, column: ( ((row + column)%2) + ((row * column) % 3) ) % 2 == 0,
]


class QrCodeBase:
    def __init__(self, ecc_level: str, mask: int, version: int= 0, encoder: Encoder | None =None):
        self.version = version
        self.mask = mask
        self.ecc_level = ecc_level
        self.format_info = self.get_format_info()
        self.code = np.zeros((1,1))
        self.placement_mask = np.zeros((1,1))
        self.encoder = encoder

    @property
    def size(self):
        return (self.version-1)*4+21

    def create_blank(self, with_code: bool = False):
        code = np.zeros((self.size, self.size)).astype(int)
        placement_mask = np.zeros((self.size, self.size))
        self._apply_separators(code, placement_mask)
        self._apply_finder(code, placement_mask)
        self._apply_alignment(code, placement_mask)
        self._apply_timing(code, placement_mask)
        self._apply_dark_module(code, placement_mask)
        self._apply_format_info(code, placement_mask)
        self._apply_version_info(code, placement_mask)
        if with_code:
            self.code = code
        self.placement_mask = placement_mask


    def get_format_info(self):
        line = find_in_csv(
            'static_data/format_information.csv',
            ['ecc_type', 'mask'],
            [self.ecc_level, self.mask]
        )
        return bitarray([int(x) for x in line[2]])

    def _apply_finder(self, code, placement_mask):
        finder_offset = self.size-7
        for i, row in enumerate(FINDER):
            for j, val in enumerate(row):
                code[i][j] = val
                code[i+finder_offset][j] = val
                code[i][j+finder_offset] = val
                placement_mask[i][j] = 1
                placement_mask[i+finder_offset][j] = 1
                placement_mask[i][j+finder_offset] = 1

    def _apply_separators(self, code, placement_mask):
        finder_offset = self.size-8
        code[:8,:8] = 0
        code[finder_offset:,:8] = 0
        code[:8,finder_offset:] = 0
        placement_mask[:8,:8] = 1
        placement_mask[finder_offset:,:8] = 1
        placement_mask[:8,finder_offset:] = 1

    def _apply_dark_module(self, code, placement_mask):
        dark_module_idx = self.size-8
        code[dark_module_idx][8] = 1
        placement_mask[dark_module_idx][8] = 1
    
    def _apply_alignment(self, code, placement_mask):
        row = find_in_csv('static_data/alignment_locations.csv', ['version'], [self.version])
        coordinates = [int(x) for x in row[1:]]
        for x, y in product(coordinates, repeat=2):
            # don't overlap finder patterns
            if placement_mask[x][y]:
                continue
            for i, row in enumerate(ALIGNMENT, start=-2):
                for j, val in enumerate(row, start=-2):
                    code[x+i][y+j] = val
                    placement_mask[x+i][y+j] = 1


    def _apply_timing(self, code, placement_mask):
        for i in range((self.version+1)*4-1):
            code[6][7+i] = i%2
            code[7+i][6] = i%2
            placement_mask[6][7+i] = 1            
            placement_mask[7+i][6] = 1            

    def _apply_format_info(self, code, placement_mask):
        start_tail = self.size - 8
        code[8, 0:6] = self.format_info[:6].tolist()
        code[8, 7] = self.format_info[6]
        code[8, start_tail:] = self.format_info[7:].tolist()
        placement_mask[8, 0:6] = 1
        placement_mask[8, 7] = 1
        placement_mask[8, start_tail:] = 1

        reversed = self.format_info[::-1].tolist() # easier to work with
        code[:6,8] = reversed[:6]
        code[7:9,8] = reversed[6:8]
        code[start_tail+1:,8] = reversed[-7:]
        placement_mask[:6,8] = 1
        placement_mask[7:9,8] = 1
        placement_mask[start_tail+1:,8] = 1

    def _apply_version_info(self, code, placement_mask):
        if self.version <7:
            return
        line = find_in_csv('static_data/version_strings.csv',['version'],[self.version])
        data = [int(x) for x in line[1]]
        section = np.array(list(zip(data[::3], data[1::3], data[2::3])))
        code[self.size-11:self.size-8, 0:6] = section.T
        code[0:6, self.size-11:self.size-8] = section
        placement_mask[self.size-11:self.size-8, 0:6] = 1
        placement_mask[0:6, self.size-11:self.size-8] = 1

    def get_position(self):
        parity_vertical = -1
        end_idx = self.size - 1
        row,col = end_idx, end_idx
        while True:
            if col < 0:
                # we know we wrap around here; therefore we must end
                break
            yield row, col
            yield row, col-1
            if(
                (row == 0
                and parity_vertical == -1) 
            or
                (row == end_idx
                and parity_vertical == 1)
            ):
                parity_vertical *= -1
                col -=2
            else:
                row += parity_vertical
            if row == 0 and col == 6:
                col -=1

    def apply_mask(self):
        mask_fn = masks[self.mask]
        for row_idx, row in enumerate(self.code):
            for col_idx, val in enumerate(row):
                if self.placement_mask[row_idx][col_idx] == 1:
                    continue
                self.code[row_idx][col_idx] = mask_fn(row_idx, col_idx) ^ val
    