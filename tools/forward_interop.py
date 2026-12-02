"""Check real producer bytes and independently inspect Balsa output with Treelite."""

import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

import treelite

from fixtures import build


def main():
    version, worker = sys.argv[1:]
    assert treelite.__version__ == version
    header = tuple(map(int, version.split(".")))
    for dtype, kind in [("float32", "deep"), ("float64", "category"), ("float64", "vector")]:
        model = build(dtype, kind=kind, stats=(kind == "deep"))
        expected = json.loads(model.dump_as_json(pretty_print=False))
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            source = directory / "producer.tl"
            model.serialize(str(source))
            data = source.read_bytes()
            assert struct.unpack_from("<iii", data) == header
            subprocess.run([worker, dtype, source, directory], check=True)
            for name in ("packed", "editable", "edited"):
                output = directory / f"{name}.tl"
                if name == "edited":
                    expected["base_scores"][0] += 1
                else:
                    assert output.read_bytes() == data, (version, kind, name)
                restored = treelite.Model.deserialize(str(output))
                assert json.loads(restored.dump_as_json(pretty_print=False)) == expected, (
                    version, kind, name
                )
        print(f"PASS Treelite {version}: {dtype} {kind}", flush=True)


if __name__ == "__main__":
    main()
