"""Find the named strings in every uncompressed APK entry. Python 3.9+, offline."""
import csv
import hashlib
from pathlib import Path
import sys
from urllib.parse import urlsplit
from zipfile import ZipFile

TERMS = (
    "nativeAvoidEfficiencyCores", "avoidEfficiencyCores", "cpuinfo_max_freq",
    "sched_setaffinity", "startAcceptedAt", "qs_direct_start_blocked_on_v2",
    "direct_start_blocked_on", "service never got the start after tile tap",
    "service never got the start after widget tap", "startUpdateDownload",
    "updateDownloadProgress", "stopUpdateDownload", "com.wildberries.",
    "wildberries", "Отправить журнал файлом",
)


def inspect(path, expected, writer):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(262144), b""):
            digest.update(chunk)
    if digest.hexdigest() != expected:
        raise SystemExit(f"SHA-256 mismatch: {path.name}")
    needles = {t: (t.encode("utf-8"), t.encode("utf-16le")) for t in TERMS}
    found = {t: [] for t in TERMS}
    with ZipFile(path) as apk:
        entries = apk.infolist()
        for entry in entries:
            data = apk.read(entry)
            for term, encodings in needles.items():
                if any(value in data for value in encodings):
                    found[term].append(entry.filename)
            del data
    for term, paths in found.items():
        writer.writerow([path.name, len(entries), term, len(paths), ", ".join(sorted(paths)) or "-"])


def main(folder):
    writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    writer.writerow(["apk", "entries", "text", "matching_entries", "paths"])
    packages = {}
    with Path(__file__).with_name("delivery.tsv").open(encoding="utf-8") as file:
        for row in csv.DictReader(file, delimiter="\t"):
            if row["id"] in {"android64", "android32"}:
                name = Path(urlsplit(row["url"]).path).name
                item = (name, row["sha256"])
                if packages.setdefault(row["id"], item) != item:
                    raise SystemExit(f"Mirrors disagree for {name}")
    for abi in ("android64", "android32"):
        name, digest = packages[abi]
        inspect(folder / name, digest, writer)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 -I -S checks/apk.py downloads")
    main(Path(sys.argv[1]))
