"""Reproduce the 19 December 2026 will package measurements. Offline, Python 3.9+."""

import argparse
import csv
import gzip
import io
import json
import re
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
MARKERS = {
    "2.1": "package:will/",
    "2.2": ("ZipPieceDownload ZipLayout ZipEnd getInstalledApk UpdateDownloadService "
            "nativeAvoidEfficiencyCores avoidEfficiencyCores cpuinfo_max_freq sched_setaffinity "
            "qs_direct_start_blocked_on_v2 startAcceptedAt appLogShareFile "
            "startUpdateDownload updateDownloadProgress stopUpdateDownload "
            "cancelUpdateNotice showUpdateNotice"),
    "2.3": ("LegacyNames keqdis_ keqtun0 keqrnel.exe wireproxy.exe ApplySystemProxy "
            "WriteConnectionSettingsBlob libxray.so libmihomo.so"),
    "6.2": ("lavender_milk pumpkin_night sakura_sky mldsa65Verify finalmask dialerProxy "
            "hysteriaSettings xtls-rprx-vision UseIP tun-other-vpn outside-vpn chain- "
            "adsrvr.org criteo.com criteo.net outbrain.com rubiconproject.com scorecardresearch.com "
            "geoip:ir geosite:ir com.idamob.tinkoff. com.wildberries. com.deliveryclub "
            "QuickConnectActivity asking_consent native.log /proc/self/fd 172.19.0.1 172.19.0.2 "
            "CRASH_NATIVE DEPENDENCY_DIED EXCESSIVE_RESOURCE_USAGE EXIT_SELF INITIALIZATION_FAILURE "
            "LOW_MEMORY PERMISSION_CHANGE SIGNALED appDetails"),
}
# Activity class names in keqdroid 0.44.1, OemAutostart.kt, lines 17–54.
ACTIVITIES = (
    "com.miui.permcenter.autostart.AutoStartManagementActivity",
    "com.coloros.safecenter.permission.startup.StartupAppListActivity",
    "com.coloros.safecenter.startupapp.StartupAppListActivity",
    "com.oppo.safe.permission.startup.StartupAppListActivity",
    "com.oneplus.security.chainlaunch.view.ChainLaunchAppListActivity",
    "com.iqoo.secure.ui.phoneoptimize.AddWhiteListActivity",
    "com.vivo.permissionmanager.activity.BgStartUpManagerActivity",
    "com.iqoo.secure.ui.phoneoptimize.BgStartUpManager",
    "com.huawei.systemmanager.startupmgr.ui.StartupNormalAppListActivity",
    "com.huawei.systemmanager.optimize.process.ProtectActivity",
    "com.asus.mobilemanager.autostart.AutoStartActivity",
)
PHRASES = ["Отправить журнал файлом", "Не удалось скачать обновление",
           "onClick: service never got the start (live="]
# Distinctive fixed portions of messages in efe4c95e. Variable values
# such as byte offsets are interpolated at runtime.
ZIP_MESSAGES = (
    "assembled update has the wrong length", "local header at ", "server ignored the range ",
    " overran", " ended after ", "installed APK ended early",
    "broken zip central directory", "zip64 entries are not supported",
)
# SHA-256 of the two databases at 8aace267, assets/bin/windows/.
REFERENCE_DATA = {
    "geoip.dat": "fcfa957050d9ac0fa83f320487e5143baeda14e1894207b40c32ed8517a78c1c",
    "geosite.dat": "b198f4aa17e9a76f92e17c2d9873ea589b96f5fe793aa249fb6b2c11b5765912",
}
MIT_SHA = "674105d071224c7078018ed8a4eab76dfcbb737dfd12d2c68f939914ada58266"


def rows(name):
    with (HERE / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def check(path, expected):
    digest = sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != expected:
        raise SystemExit(f"SHA-256 mismatch: {path.name} ({digest.hexdigest()})")


def translations(folder):
    values = set()
    for item in rows("translations.tsv"):
        path = folder / item["file"]
        check(path, item["sha256"])
        data = json.loads(path.read_text(encoding="utf-8"))
        for key, text in data.items():
            if not key.startswith("@") and isinstance(text, str) and len(text) >= 12:
                if "{" not in text and re.search("[а-яА-Я]", text):
                    values.add(text)
    return values


def has(data, text):
    return text.encode("utf-8") in data or text.encode("utf-16le") in data


def apk_version(tool, path):
    result = subprocess.run([str(tool), "dump", "badging", str(path.resolve())],
                            stdout=subprocess.PIPE, check=True)
    package = next((line for line in result.stdout.splitlines()
                    if line.startswith(b"package: ")), b"")
    attrs = dict(re.findall(rb"(\w+)='([^']*)'", package))
    if not all(attrs.get(k) for k in (b"name", b"versionName", b"versionCode")):
        raise SystemExit(f"Could not read package version from {path.name}")
    return [(k.decode(), attrs[k].decode()) for k in (b"name", b"versionName", b"versionCode")]


def measurements(key, names, read, labels, output):
    def emit(member, name, value):
        output.writerow([key, member, name, int(value) if isinstance(value, bool) else value])

    def member(suffix):
        found = [n for n in names if n.endswith("/" + suffix)]
        if len(found) != 1:
            raise SystemExit(f"{key}: expected one {suffix}, found {len(found)}")
        return found[0]

    def load(name):
        data = read(name)
        emit(name, "sha256", sha256(data).hexdigest())
        return data

    app = member({"windows": "app.so", "macos": "App"}.get(key, "libapp.so"))
    targets = [app] + sorted(n for n in names if re.fullmatch(r"classes\d*\.dex", n))
    if key.startswith("android"):
        targets.append(member("libshoes.so"))
    if key == "windows":
        targets.append("will.exe")
    for path in targets:
        data = load(path)
        for group, words in MARKERS.items():
            for word in words.split():
                emit(path, group + " " + word, has(data, word))
        for text in PHRASES:
            emit(path, "text " + text, has(data, text))
        if path == app and key.startswith("android"):
            for text in ZIP_MESSAGES:
                emit(path, "2.2 ZIP " + text.strip(), has(data, text))
            for text in ("Protokoll als Datei senden", "ارسال گزارش به‌صورت فایل"):
                emit(path, "2.2 log " + text, has(data, text))
        if key == "windows":
            for text in ("PROCESS-NAME,keqrnel.exe,DIRECT",
                         "foreach ($name in @('will', 'keqrnel', 'mihomo', 'xray', 'sing-box'))"):
                emit(path, "2.3 " + text, has(data, text))
        if path.endswith(".dex"):
            for marker in ("direct_start_blocked_on", "service never got the start after tile tap"):
                emit(path, "will tile " + marker, has(data, marker))
            for activity in ACTIVITIES:
                # ASCII string_data_item with a one-byte ULEB128 length and a NUL terminator.
                raw = activity.encode("ascii")
                if len(raw) >= 128:
                    raise ValueError("Activity name exceeds single-byte length")
                emit(path, "6.2 activity " + activity, bytes([len(raw)]) + raw + b"\0" in data)
        if path == app and labels is not None:
            emit(path, "6.2 distinct ARB candidates", len(labels))
            hits = [text for text in labels if has(data, text)]
            emit(path, "6.2 distinct ARB strings", len(hits))
            emit(path, "6.2 strings >=40 chars", sum(len(t) >= 40 for t in hits))
            for phrase in sorted(t for t in hits if len(t) >= 40):
                emit(path, "6.2 long phrase", phrase)
        if path == "will.exe":
            emit(path, "2.4 All rights reserved.", has(data, "All rights reserved."))
            emit(path, "2.4 Copyright (C) 2026 space.willvpn. All rights reserved.",
                 has(data, "Copyright (C) 2026 space.willvpn. All rights reserved."))

    notices = member("NOTICES.Z")
    raw = gzip.decompress(load(notices))
    for title in ("GNU GENERAL PUBLIC LICENSE", "GNU AFFERO GENERAL PUBLIC LICENSE"):
        emit(notices, "2.4 " + title, has(raw, title))
    core = member("will-core.txt")
    text = load(core).replace(b"\r\n", b"\n")
    for label in ("shoes 0.3.6", "Alex Lau", "gotatun 0.10.2", "MPL-2.0",
                  "https://crates.io/crates/gotatun"):
        emit(core, "3 " + label, has(text, label))
    start = text.find(b"Copyright (c) 2021-2023 Alex Lau <")
    emit(core, "3 shoes MIT (1073 bytes, LF)", start >= 0 and
         sha256(text[start:start + 1073]).hexdigest() == MIT_SHA)
    routing = member("routing.txt")
    emit(routing, "2.3 keqdroid", has(load(routing), "keqdroid"))
    for font in ("Comfortaa", "Montserrat", "Rubik"):
        load(member(font + "-Variable.ttf"))
    for db, digest in REFERENCE_DATA.items():
        path = member(db)
        emit(path, "2.3 keqdroid 8aace267", sha256(load(path)).hexdigest() == digest)
    for path in sorted(n for n in names if n.endswith(".frag")):
        emit(path, "2.3 shader", "present")
    emit("package", "2.3 geoip-lite.dat", any(n.endswith("/geoip-lite.dat") for n in names))
    with ZipFile(io.BytesIO(load(member("routing-sources.zip")))) as archive:
        for name in sorted(archive.namelist()):
            if not archive.getinfo(name).is_dir():
                emit("routing-sources.zip/" + name, "sha256", sha256(archive.read(name)).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="directory containing one or more listed files")
    parser.add_argument("--mac-contents", type=Path, help="Contents of will.app from the listed DMG")
    parser.add_argument("--arb", type=Path, help="directory with the four files in translations.tsv")
    parser.add_argument("--aapt", type=Path, help="path to Android SDK Build Tools aapt for APK versions")
    args = parser.parse_args()
    files = {}
    manifest = {}
    for item in rows("delivery.tsv"):
        manifest[item["id"]] = (item["url"].rsplit("/", 1)[1], item["sha256"])
    for key, (name, digest) in manifest.items():
        path = args.folder / name
        if path.is_file():
            check(path, digest)
            files[key] = path
            print("SHA-256 OK", name, file=sys.stderr)
        else:
            print("SKIP", name, file=sys.stderr)
    if not files:
        parser.error("no matching files")
    if args.mac_contents and "macos" not in files:
        parser.error("--mac-contents requires the DMG in the input folder")
    labels = translations(args.arb) if args.arb else None
    output = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    output.writerow(["package", "member", "check", "result"])
    for key in ("android64", "android32", "windows"):
        if key in files:
            if key.startswith("android") and args.aapt:
                for attr, value in apk_version(args.aapt.resolve(strict=True), files[key]):
                    output.writerow([key, "AndroidManifest.xml", attr, value])
            with ZipFile(files[key]) as z:
                measurements(key, z.namelist(), z.read, labels, output)
    if args.mac_contents:
        root = args.mac_contents
        names = [str(p.relative_to(root)) for p in root.rglob("*")
                 if p.is_file() and not p.is_symlink()]
        measurements("macos", names, lambda n: (root / n).read_bytes(), labels, output)
    elif "macos" in files:
        print("DMG digest only. For bundle contents use --mac-contents.", file=sys.stderr)


if __name__ == "__main__":
    main()
