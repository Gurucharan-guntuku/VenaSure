"""Build runnable VenaSure zipapps from the extracted original source."""
from pathlib import Path
import argparse
import gzip
import zipfile

ROOT = Path(__file__).resolve().parent

def build(output, depth=True):
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    server = ROOT / ("src/__main__.py" if depth else "legacy/precision_server.py")
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("__main__.py", server.read_bytes())
        archive.writestr("index.html.gz", gzip.compress((ROOT / "src/index.html").read_bytes(), mtime=0))
        if depth:
            archive.writestr("depth.html", (ROOT / "src/depth.html").read_bytes())
    return output

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=["depth", "precision", "both"], default="both")
    args = parser.parse_args()
    for variant in ("depth", "precision"):
        if args.variant in (variant, "both"):
            print(build(ROOT / "dist" / f"VenaSure-{variant.title()}.pyz", variant == "depth"))
