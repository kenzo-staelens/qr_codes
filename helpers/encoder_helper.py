import csv
from .csv_helper import find_in_csv

from encoders.encoder import Encoder, MetaData
from encoders.numeric_encoder import NumericEncoder
from encoders.alpha_encoder import AlphaEncoder
from encoders.byte_encoder import ByteEncoder


ENCODER_ORDER: list[type[Encoder]] = [
    NumericEncoder,
    AlphaEncoder,
    ByteEncoder,
]


def get_encoder(data) -> type[Encoder]:
    for encoder in ENCODER_ORDER:
        if encoder.can_encode(data):
            return encoder
    raise ValueError('Cannot encode %s' % data)

def get_encoder_by_indicator(indicator: int) -> type[Encoder]:
    for encoder in ENCODER_ORDER:
        if encoder.indicator == indicator:
            return encoder
    raise ValueError('Could not determine encoder for indicator %s' % indicator)

def get_metadata(level, indicator, data_length):
    # version,level,indicator,characters,count_indicator_size,codewords
    line = find_in_csv(
        'static_data/encoding_data.csv',
        ["level", "indicator", "characters"],
        [level, str(indicator), lambda row_value: int(row_value)>=data_length]
    )
    a= MetaData(
    int(line[0]),
    line[1],
    int(line[2]),
    int(line[3]),
    int(line[4]),
    int(line[5])
    )
    with open('static_data/encoding_data.csv', 'r') as f:
        csv_file = csv.reader(f, delimiter=',')
        next(csv_file)
        
        for line in csv_file:
            if line[1] == level and int(line[2]) == indicator and int(line[3])>= data_length:
                b= MetaData(
                    int(line[0]),
                    line[1],
                    int(line[2]),
                    int(line[3]),
                    int(line[4]),
                    int(line[5])
                    )
                if a != b:
                    raise ValueError()
                return b