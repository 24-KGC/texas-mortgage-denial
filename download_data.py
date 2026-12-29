"""Download the raw HMDA files used in this project into data/raw/.

Source: HMDA Data Browser (CFPB / FFIEC), https://ffiec.cfpb.gov/data-browser/
Filter: Texas, action taken 1, 2 or 3 (approved or denied applications).

Usage:
    python download_data.py              # 2022 and 2023, enough for the main notebooks (about 610 MB)
    python download_data.py --all        # 2021 to 2025, for every notebook (about 1.7 GB)
    python download_data.py 2024 2025    # chosen years

Needs only the Python standard library. This script was drafted with Claude (Anthropic).
"""
import argparse
import hashlib
import sys
import urllib.request
from pathlib import Path

URL = "https://ffiec.cfpb.gov/v2/data-browser-api/view/csv?states=TX&years={year}&actions_taken=1,2,3"
RAW = Path(__file__).resolve().parent / "data" / "raw"
CHUNK = 1024 * 1024

# SHA-256 of the files used in the report, to show whether the source has changed since.
CHECKSUMS = {
    2021: "0f17f50feb1524436c4fb381f81e31f20d8add7a21434157b9379235a9a1af37",
    2022: "6df0e8d3071bff01b939e486dec1f4ae5115de71f2550944f454c4a1cd5877ff",
    2023: "086c0c874440282a33536f1b1a18abc3a2a231ee1e1edcd91f7b9e2588add985",
    2024: "874efb7721246d8b5eca5d808ce2c3046d47049ad383b7c1daf15c6ceeb5255f",
    2025: "3abc1ec4e60ad714a191f3b0b2da91008926a428999a30ddbf2a8a56dc8858da",
}


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        while chunk := file.read(CHUNK):
            digest.update(chunk)
    return digest.hexdigest()


def download(year):
    """Save one year to a temporary name, then rename it, so a broken download is never mistaken for a full one."""
    path = RAW / f"hmda_TX_{year}.csv"
    if not path.exists():
        part = path.with_name(path.name + ".part")
        request = urllib.request.Request(URL.format(year=year), headers={"User-Agent": "python-urllib"})
        print(f"{year}: downloading...", flush=True)
        with urllib.request.urlopen(request, timeout=120) as response, open(part, "wb") as file:
            while chunk := response.read(CHUNK):
                file.write(chunk)
        part.replace(path)
    same = sha256(path) == CHECKSUMS[year]
    size = path.stat().st_size / 1e6
    print(f"{year}: {size:,.0f} MB, " + ("matches the file used in the report" if same else
          "DIFFERENT from the file used in the report (incomplete, or updated by the CFPB since)"))
    return same


def main():
    parser = argparse.ArgumentParser(description="Download the raw HMDA files for Texas.")
    parser.add_argument("years", nargs="*", type=int, choices=list(CHECKSUMS), help="years to download (default: 2022 2023)")
    parser.add_argument("--all", action="store_true", help="download 2021 to 2025")
    args = parser.parse_args()
    RAW.mkdir(parents=True, exist_ok=True)
    years = list(CHECKSUMS) if args.all else (args.years or [2022, 2023])
    return 0 if all([download(year) for year in years]) else 1


if __name__ == "__main__":
    sys.exit(main())
