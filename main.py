from qr_format import QrCodeWriter, QrCodeReader
import numpy as np
from PIL import Image
import sys
np.set_printoptions(threshold=sys.maxsize)

data = np.genfromtxt('newqr.csv', delimiter=',').astype(int)
def render(qr_code: np.ndarray):
    scale_by = 10
    render_data = (1  - qr_code.copy())*255
    render_data = render_data.repeat(scale_by, axis=0).repeat(scale_by, axis=1)
    img = Image.fromarray(render_data.astype('uint8'), mode='L')
    img.show()

# data = "CSCBE{''qsdfsq'}"
# qr = QrCodeWriter('H', 2, data)
# qr.generate()
# render(qr.code)
reader = QrCodeReader(data)
print(reader.decode())