"""Step 0: Download the Online Retail II dataset from the UCI Machine Learning Repository."""
from pathlib import Path
import io
import urllib.request
import zipfile

URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"

if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    print(f"Downloading {URL} ...")
    with urllib.request.urlopen(URL) as resp:
        zipfile.ZipFile(io.BytesIO(resp.read())).extractall(RAW)
    print("Saved to", RAW)
