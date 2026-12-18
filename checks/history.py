"""Reproduce the file and line evidence in history.tsv using local Git objects.
Pass --keqdroid PATH for public rows, --will PATH for the private repository,
or both for the complete table. No network, worktree or checkout is needed.
"""
import argparse
import csv
import json
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

REVISIONS = {
    "d73c82c": ("keqdroid", "d73c82c9e557ff9c65cac52edd0f64853ca7f9f3"),
    "efe4c95e": ("keqdroid", "efe4c95ef5f8c93958bc90b86983bb94e0f5a14c"),
    "5516e0da": ("keqdroid", "5516e0da3983fffd57880af1c7d43e4bd85b926c"),
    "fef64820": ("keqdroid", "fef648201a6863b4840b59ed99087af66e9bb15f"),
    "4a789806": ("keqdroid", "4a789806cf77f4cbe35bd22fbede718faa45dd4d"),
    "6a92a86e": ("keqdroid", "6a92a86ed0457362a8a92f4a7d267f5ff9bb500f"),
    "d04b225": ("will", "d04b2256ab5818c0d9c8ed8cb304bc89f181bc7b"),
    "1d7227b": ("will", "1d7227b5d0634452e4b53adc365d862a956e8ece"),
    "ae3e636": ("will", "ae3e6362153cf2559bda79a2eda2a000b95d7db6"),
    "94a4a4d": ("will", "94a4a4d2b435490d42a042e699fd2cdd83984d60"),
    "db1014a": ("will", "db1014a76209705938e3109c0e91bf5b708e3550"),
    "5f3954f": ("will", "5f3954f3acf6fb8dc3917211bd744acc11bf7c68"),
    "6b01908": ("will", "6b0190861b75d33305163ff12c2203a32f699048"),
    "9d58879": ("will", "9d58879bc512e545bd3215ae17711c3ec615fd35"),
    "51f7d1b": ("will", "51f7d1bf053ff711123732e961efdef73a34f3e0"),
    "6290ae0": ("will", "6290ae04742743499546ce6cf800ef50fcb92931"),
    "9891456": ("will", "9891456bd9704cf4c98d73d7341311785045b0e1"),
    "b49a6ca": ("will", "b49a6caba8ae9a48b45cf1f1291a26b5821dfb7f"),
    "2cf7cc0": ("will", "2cf7cc08a589b505ce52001ec1aac939947986ff"),
    "ad8e2c6": ("will", "ad8e2c669534f13b881449bf30c48d80df486d20"),
    "39140b6": ("will", "39140b6a533f6ab2a7b3ce1d2b9250044d045b24"),
    "90b683a": ("will", "90b683a1f8759606e3140b287ca6601dee98c7e2"),
    "ecbfbd3": ("will", "ecbfbd34bf3f6b9a46790a0e2cc3b282ab83d3ca"),
    "5432d0d": ("will", "5432d0d34a02cc5894478b991d4e0781bf6f823f"),
    "583559d": ("will", "583559da5f012b0aabfd71c2a38fa11d04d6154d"),
    "a476ff5": ("will", "a476ff556088e5aa8000305c79091250771d9cc2"),
}
APP = "android/app/src/main/kotlin/space/willvpn/client/"
KEQ = "android/app/src/main/kotlin/com/keqdroid/keqdroid/"
SHOES = "lib/core/shoes_config.dart"
OLD_SHOES = "lib/utils/shoes_config.dart"
AUTOSTART = APP + "OemAutostart.kt"
VENDOR = APP + "VendorAutostart.kt"
LOG = "lib/ui/settings/app_log_page.dart"
ZIP = "lib/services/zip_piece_download.dart"
NOTIFY = "lib/services/update_download_notice.dart"
OTA = "lib/core/apk_ota.dart"
SPEED = "lib/ui/speedtest_page.dart"
APPS = "lib/core/russian_apps.dart"
ROUTES = "lib/core/routing.dart"
PALETTES = "lib/ui/palettes.dart"
CURRENT = "ecbfbd3 5432d0d 583559d a476ff5"


def git(root, *args):
    return subprocess.check_output(["git", "-C", root, *args])


@lru_cache(maxsize=None)
def tree(root, commit):
    raw = git(root, "ls-tree", "-r", "-z", commit)
    return {entry.split(b"\t", 1)[1].decode(): entry.split()[2].decode()
            for entry in raw.split(b"\0") if entry}


@lru_cache(maxsize=32)
def blob(root, oid):
    return git(root, "cat-file", "blob", oid)


@lru_cache(maxsize=None)
def authored(root, commit):
    return git(root, "show", "-s", "--format=%aI", commit).decode().strip()


def samples():
    for rev in ("d73c82c", "d04b225", "db1014a"):
        yield rev, "lib/utils/routing_presets.dart", ["adsrvr.org", "geoip:ir"]
        yield rev, "lib/utils/russian_apps.dart", ["com.wildberries.", "com.deliveryclub"]
        yield rev, "lib/app/app.dart", ["sakura_sky"]
        yield rev, "lib/l10n/app_ru.arb", ["settingsPingKeepAlive", "appLogShareFile"]
    yield "d73c82c", "lib/utils/config_gen.dart", ["mldsa65Verify", "chain-", "outside-vpn"]
    yield "d73c82c", KEQ + "OemAutostart.kt", ["appDetails"]
    yield "efe4c95e db1014a ad8e2c6 " + CURRENT, ZIP, ["class ZipPieceDownload"]
    yield "5516e0da db1014a ad8e2c6 " + CURRENT, NOTIFY, ["startUpdateDownload"]
    yield "fef64820", KEQ + "NativeHelper.kt", ["nativeAvoidEfficiencyCores"]
    yield "db1014a ad8e2c6 " + CURRENT, APP + "NativeHelper.kt", ["nativeAvoidEfficiencyCores"]
    yield "4a789806", KEQ + "QuickConnect.kt", ["acceptedAt < sentAt"]
    yield "6a92a86e", "lib/l10n/app_ru.arb", ["appLogShareFile"]
    yield "1d7227b db1014a", OLD_SHOES, ["mldsa65Verify", "dialerProxy", "finalmask", "hysteriaSettings"]
    yield "5f3954f ad8e2c6 " + CURRENT, SHOES, [
        "mldsa65Verify", "dialerProxy", "hysteriaSettings", "finalmask",
        "xtls-rprx-vision", "tun-other-vpn", "outside-vpn"]
    yield CURRENT, "lib/core/chain.dart", ["chain-"]
    yield CURRENT, "lib/core/proxy_link.dart", ["UseIP"]
    yield "94a4a4d db1014a", "lib/services/update_service.dart", ["AndroidApkOta.assemble", "ZipPieceDownload.assemble"]
    yield "ecbfbd3 5432d0d", "lib/core/updater.dart", ["ApkOta.assemble", "ZipPieceDownload"]
    yield "94a4a4d db1014a", "lib/services/android_apk_ota.dart", ["fromSha256"]
    yield "2cf7cc0 ad8e2c6 " + CURRENT, OTA, ["fromSha256"]
    yield "94a4a4d db1014a 2cf7cc0 " + CURRENT, APP + "ApkOta.kt", ["FileByFileV1DeltaApplier"]
    yield "db1014a", "lib/ui/will/will_speedtest_screen.dart", ["startUpdateDownload", "invokeMethod"]
    yield "9d58879 ad8e2c6 " + CURRENT, SPEED, [
        "_background(String", "startUpdateDownload", "updateDownloadProgress", "stopUpdateDownload"]
    yield "ae3e636 db1014a", APP + "WillVpnService.kt", ["startAcceptedAt", "qs_direct_start_blocked_on_v2"]
    yield "ad8e2c6 " + CURRENT, APP + "VpnTileService.kt", ["after tile tap", "2500", "sentAt >= 2000"]
    yield "ad8e2c6 " + CURRENT, APP + "WillWidgets.kt", ["direct_start_blocked_on"]
    yield "db1014a ad8e2c6 39140b6 " + CURRENT, AUTOSTART, ["appDetails"]
    yield "39140b6 " + CURRENT, VENDOR, ["appDetails", "MATCH_DEFAULT_ONLY"]
    yield "9891456 ad8e2c6 90b683a " + CURRENT, LOG, ["_all()", "processExits()", ").wait;", "will-log.txt"]
    yield "6290ae0 ad8e2c6 90b683a " + CURRENT, APPS, ["com.wildberries.", "'wildberries'", "com.deliveryclub"]
    yield "6b01908 ad8e2c6 90b683a " + CURRENT, ROUTES, ["adsrvr.org", "geoip:ir", "geosite:ir"]
    yield "51f7d1b ad8e2c6 " + CURRENT, PALETTES, ["sakura_sky", "willStyledScheme", "ocean", "pumpkin_night"]
    yield "b49a6ca " + CURRENT, "lib/ui/settings/all_settings.dart", ["Мерить по прогретому соединению"]


def compare_files(args, writer):
    with Path(__file__).with_name("references.tsv").open(encoding="utf-8") as source:
        refs = [row["commit"].split("/")[-1] for row in csv.DictReader(source, delimiter="\t")]
    def entries(ref):
        if not args.trees:
            return tree(args.keqdroid, ref).items()
        data = json.loads((args.trees / (ref + ".json")).read_text(encoding="utf-8"))
        if data["sha"] != ref or data["truncated"]:
            raise ValueError("Invalid tree: " + ref)
        return [(item["path"], item["sha"]) for item in data["tree"] if item["type"] == "blob"]

    upstream = {oid for ref in refs for path, oid in entries(ref)
                if path.endswith((".dart", ".kt"))}
    writer.writerow(["revision", "paths", "unique_blobs", "identical_blobs"])
    all_paths = []
    for ref in CURRENT.split()[1:]:
        files = [oid for path, oid in tree(args.will, REVISIONS[ref][1]).items()
                 if (path.startswith("lib/") and path.endswith(".dart")) or
                 ("/src/main/" in path and path.endswith(".kt"))]
        all_paths.extend(files)
        writer.writerow([ref, len(files), len(set(files)), len(set(files) & upstream)])
    writer.writerow(["total", len(all_paths), len(set(all_paths)), len(set(all_paths) & upstream)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--keqdroid")
    parser.add_argument("--will")
    parser.add_argument("--files", action="store_true", help="compare whole files across both projects")
    parser.add_argument("--trees", type=Path, help="directory of recursive keqdroid GitHub trees (<sha>.json) for --files")
    args = parser.parse_args()
    if not (args.keqdroid or args.will):
        parser.error("provide a local repository")
    writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    if args.files:
        if not ((args.keqdroid or args.trees) and args.will):
            parser.error("--files requires both repositories")
        return compare_files(args, writer)
    writer.writerow(["project", "commit", "author_date", "path", "file_sha256", "marker", "lines",
                     "matching_lines_sha256", "without_package_sha256"])
    for refs, path, markers in samples():
        for ref in refs.split():
            project, commit = REVISIONS[ref]
            root = getattr(args, project)
            if not root:
                continue
            date = authored(root, commit)
            oid = tree(root, commit).get(path)
            if not oid:
                writer.writerow([project, commit, date, path, "absent", "-", "-", "-", "-"])
                continue
            raw = blob(root, oid)
            digest = sha256(raw).hexdigest()
            lines = raw.decode("utf-8").splitlines()
            body = "-"
            if path.endswith(".kt") and raw.startswith(b"package "):
                body = sha256(raw.partition(b"\n")[2]).hexdigest()
            for marker in markers:
                hits = [i for i, line in enumerate(lines, 1) if marker in line]
                text = "\n".join(lines[i - 1].strip() for i in hits)
                writer.writerow([project, commit, date, path, digest, marker, ",".join(map(str, hits)),
                                 sha256(text.encode()).hexdigest() if hits else "absent", body])


if __name__ == "__main__":
    main()
