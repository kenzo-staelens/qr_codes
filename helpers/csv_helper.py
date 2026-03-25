import csv
from collections.abc import Callable


def is_value(find_value, csv_data):
    if not isinstance(find_value, Callable):
        return str(find_value) == csv_data
    return find_value(csv_data)

def find_in_csv(filename, keys, values):
    with open(filename, 'r') as f:
        csv_file = csv.reader(f, delimiter=',')
        header = next(csv_file)
        indexes = [header.index(key) for key in keys]
        for line in csv_file:
            if all(
                is_value(
                    values[search_idx], 
                    line[data_idx]
                )
                for search_idx, data_idx
                in enumerate(indexes)
            ):
                return line