"""Download Cookie Cats A/B Test & UCI Bank Marketing datasets."""

from __future__ import annotations

from pathlib import Path
import urllib.request
import zipfile

DATA_DIR = Path(__file__).resolve().parent
RAW_DIR = DATA_DIR / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

URLS = {
    "cookie_cats.csv": "https://raw.githubusercontent.com/ryanschaub/Mobile-Games-A-B-Testing-with-Cookie-Cats/master/cookie_cats.csv",
    "bank_marketing.zip": "https://archive.ics.uci.edu/static/public/222/bank+marketing.zip",
}


def download_all() -> None:
    if not (DATA_DIR / "cookie_cats.csv").exists() and not (RAW_DIR / "cookie_cats.csv").exists():
        print("Downloading cookie_cats.csv...")
        urllib.request.urlretrieve(URLS["cookie_cats.csv"], DATA_DIR / "cookie_cats.csv")

    zip_path = RAW_DIR / "bank_marketing.zip"
    if not zip_path.exists():
        print("Downloading bank_marketing.zip...")
        urllib.request.urlretrieve(URLS["bank_marketing.zip"], zip_path)

    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(RAW_DIR)

    nested_zip = RAW_DIR / "bank-additional.zip"
    if nested_zip.exists():
        with zipfile.ZipFile(nested_zip, "r") as nzf:
            nzf.extractall(RAW_DIR)

    print("Datasets ready in", DATA_DIR)


if __name__ == "__main__":
    download_all()
