"""int8 static quantization with better calibration.
Usage (from the ai folder):
  python quantize_int8.py <images_folder> <out.onnx> [minmax|entropy|percentile] [exclude_last]
Examples:
  python quantize_int8.py D:\\NEU-CLS models/int8_percentile.onnx percentile
  python quantize_int8.py D:\\NEU-CLS models/int8_percentile_keeplast.onnx percentile exclude_last
Note: calibration images should come from the TRAIN split. If you only have the full image
folder, say so in your results table (small leakage risk)."""
import glob
import random
import sys

import onnx
from onnxruntime.quantization import (CalibrationDataReader, CalibrationMethod,
                                      QuantFormat, QuantType, quantize_static)

from preprocess import load_image

MODEL = "models/neu_mobilenetv2.onnx"
N_CALIB = 200


class Reader(CalibrationDataReader):
    def __init__(self, paths, input_name, size):
        self.data = iter({input_name: load_image(p, size)} for p in paths)

    def get_next(self):
        return next(self.data, None)


def main():
    folder, out = sys.argv[1], sys.argv[2]
    method = sys.argv[3] if len(sys.argv) > 3 else "percentile"
    exclude = len(sys.argv) > 4 and sys.argv[4] == "exclude_last"
    exts = ("*.bmp", "*.png", "*.jpg", "*.jpeg")
    paths = [p for e in exts for p in glob.glob(f"{folder}/**/{e}", recursive=True)]
    if not paths:
        sys.exit(f"No images found under {folder}")
    random.seed(0)
    random.shuffle(paths)
    paths = paths[:N_CALIB]
    model = onnx.load(MODEL)
    input_name = model.graph.input[0].name
    dims = model.graph.input[0].type.tensor_type.shape.dim
    size = dims[2].dim_value or 224          # image size read from the model itself
    last = model.graph.node[-1].name
    print(f"image size {size} | {len(paths)} calibration images | method={method} | exclude last node: {last if exclude else 'no'}")
    quantize_static(
        MODEL, out, Reader(paths, input_name, size),
        quant_format=QuantFormat.QDQ,
        activation_type=QuantType.QUInt8,
        weight_type=QuantType.QInt8,
        per_channel=True,
        calibrate_method={"minmax": CalibrationMethod.MinMax,
                          "entropy": CalibrationMethod.Entropy,
                          "percentile": CalibrationMethod.Percentile}[method],
        nodes_to_exclude=[last] if exclude else [],
    )
    print("saved", out)


if __name__ == "__main__":
    main()
