"""Offline cross-checks. Use files and original names from the delivery and translation tables."""
import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import runpy
import sys
from zipfile import ZipFile

verify = runpy.run_path(str(Path(__file__).with_name("verify.py")))
rows, check = verify["rows"], verify["check"]


def package(folder, key, previous=False):
    manifest = "delivery-20261218.tsv" if previous else "delivery.tsv"
    item = next(row for row in rows(manifest) if row["id"] == key)
    path = folder / item["url"].split("/")[-1]
    check(path, item["sha256"])
    return path


def measure(path, key, phrases):
    stream = io.StringIO()
    with ZipFile(path) as archive:
        verify["measurements"](key, archive.namelist(), archive.read, phrases,
                               csv.writer(stream, delimiter="\t", lineterminator="\n"))
    stream.seek(0)
    return list(csv.reader(stream, delimiter="\t"))


def compare(args, labels, output):
    output.writerow(["abi", "member", "check", "1.3.18", "1.3.19", "equal"])
    for key, abi in [("android64", "arm64-v8a"), ("android32", "armeabi-v7a")]:
        before = measure(package(args.folder, key, True), key, labels)
        after = measure(package(args.folder, key), key, labels)
        if [x[:3] for x in before] != [x[:3] for x in after]:
            raise SystemExit("Unequal check lists: " + abi)
        for old, new in zip(before, after):
            output.writerow([abi, new[1], new[2], old[3], new[3], int(old[3] == new[3])])


def translations(args, labels, output):
    keys = {label: [] for label in labels}
    for ref in rows("translations.tsv"):
        data = json.loads((args.folder / ref["file"]).read_text(encoding="utf-8"))
        for key, value in data.items():
            if not key.startswith("@") and isinstance(value, str) and value in keys:
                keys[value].append(ref["file"].split(".")[0] + ":" + key)
    hits = {label: [] for label in labels}
    for key in ["android64", "android32", "windows", "macos"]:
        if key == "macos":
            if not args.mac_contents:
                continue
            package(args.folder, key)
            module = (args.mac_contents / "Frameworks/App.framework/Versions/A/App").read_bytes()
        else:
            with ZipFile(package(args.folder, key)) as archive:
                suffix = "/libapp.so" if key.startswith("android") else "data/app.so"
                name, = [name for name in archive.namelist() if name.endswith(suffix)]
                module = archive.read(name)
        digest = sha256(module).hexdigest()
        if not any(r["package"] == key and r["check"] == "sha256" and r["result"] == digest
                   for r in rows("results.tsv")):
            raise SystemExit("Unexpected module: " + key)
        for text in labels:
            hits[text].append(int(verify["has"](module, text)))
        del module
    output.writerow(["characters", "android64", "android32", "windows"]
                    + (["macos"] if args.mac_contents else [])
                    + ["arb_keys", "sha256_utf8"] + (["text"] if args.text else []))
    for text in sorted(labels, key=lambda x: (-len(x), x)):
        if any(hits[text]):
            output.writerow([len(text), *hits[text], ", ".join(sorted(keys[text])),
                             sha256(text.encode("utf-8")).hexdigest()] + ([text] if args.text else []))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["android", "phrases"])
    parser.add_argument("folder", type=Path)
    parser.add_argument("--mac-contents", type=Path, help="Contents of will.app on the verified disk image")
    parser.add_argument("--text", action="store_true", help="show matched phrases locally")
    args = parser.parse_args()
    output = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    labels = verify["translations"](args.folder)
    (compare if args.mode == "android" else translations)(args, labels, output)


if __name__ == "__main__":
    main()
