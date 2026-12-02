"""Exercise the public packed and editable APIs on a producer checkpoint."""

from std.sys import argv
from balsa import load, load_editable, save, ValidationOptions


def check[dtype: DType](source: String, directory: String) raises:
    var checked = ValidationOptions(enabled=True)
    var packed = load[dtype](source, options=checked)
    save(packed, directory + "/packed.tl")

    var model = load_editable[dtype](source, options=checked)
    save(model, directory + "/editable.tl", options=checked)
    model.base_scores[0] += 1
    save(model, directory + "/edited.tl", options=checked)


def main() raises:
    var args = argv()
    if args[1] == "float32":
        check[DType.float32](args[2], args[3])
    elif args[1] == "float64":
        check[DType.float64](args[2], args[3])
    else:
        raise Error("Unsupported test precision")
