<p align="center">
  <a href="./README.md"><img src="assets/ru.svg" width="136" alt="Русский"></a>&nbsp;
  <a href="./README.en.md"><img src="assets/en-active.svg" width="136" alt="English"></a>
</p>

<h1 align="center">will and keqdroid</h1>

<p align="center">Response to Lemonochka’s analysis · 19 December 2026</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/platforms-dark.svg">
    <img src="assets/platforms.svg" width="556" alt="Android 1.3.19, Windows 1.4.14 and macOS 1.4.9">
  </picture>
</p>

<p align="center">
  <a href="#code">Code history</a> · <a href="#apk">APK comparison</a> · <a href="#licenses">Licenses</a> · <a href="#tests">Run the checks</a>
</p>

On 6 December, Lemonochka published [an analysis of the will VPN client](https://gist.github.com/Lemonochka/69ae8afefe17212e4d1994f65bbaef38/45509a5fbeea2f1cb2ed866b58873163e2226b63). He identified keqdroid code in earlier builds and questioned whether will could be distributed without the client source. On 18 December, my hosting provider forwarded a second complaint about the APK downloads.

The analysis covers Android 1.2.52 and [1.3.1](https://gist.github.com/Lemonochka/69ae8afefe17212e4d1994f65bbaef38/45509a5fbeea2f1cb2ed866b58873163e2226b63#62-continued-keqdroid-code-and-string-overlap-under-obfuscation). On the day of the complaint the Android links served 1.3.18. The notice gives neither a version number nor a checksum that would identify the APK the complainant examined.

Version 1.3.19 came out on 19 December. I compared it with 1.3.18 and checked the examples from the analysis against the new releases on all three platforms. **The 86–87% figure describes earlier builds.** To find out what remains of keqdroid in will, I traced the files behind those examples.

<details>
<summary>Complaints, appeals and download links on 18 and 19 December</summary>

The notice dated 18 December at 19:17 UTC refers to a warning on 14 December and names two domains. It does not identify the complainant. I appealed all previous complaints. As of 19 December, the provider had yet to reply to the last two appeals.

At 19:15 UTC, `/android` and `/tv` on `dl.steelrat.space` and `upl.willpss.cc` [pointed to the two 1.3.18 APKs](checks/requests-20261218.tsv). I requested 16 bytes from each URL. I recorded [full download checksums](checks/delivery-20261218.tsv) separately.

The [release feeds](checks/feeds.tsv) changed at 08:05 UTC on 19 December. When I [checked the links again](checks/requests.tsv) on both hosts and on `upl.steelrat.space`, direct links to the previous APK, ZIP, EXE and DMG files returned `404`. The old Linux AppImage URL served a web page.

</details>

<a name="code"></a>

## How keqdroid code entered will

The first commit in the original will history, `d04b225` on 5 November, names [keqdroid 0.33.0](https://github.com/Lemonochka/keqdroid/blob/d73c82c9e557ff9c65cac52edd0f64853ca7f9f3/LICENSE) as its starting point. Two files containing routing rules and app identifiers match that release byte for byte. Later versions of will also included changes that keqdroid had released under the [AGPLv3](https://github.com/Lemonochka/keqdroid/blob/efe4c95ef5f8c93958bc90b86983bb94e0f5a14c/LICENSE).

| File in keqdroid | Match in will | What remains in Android 1.3.19 |
|---|---|---|
| [`routing_presets.dart`](https://github.com/Lemonochka/keqdroid/blob/d73c82c9e557ff9c65cac52edd0f64853ca7f9f3/lib/utils/routing_presets.dart#L40-L59) | Entire file in `d04b225` | The six ad domains in the analysis and Iran rules in `routing.dart` |
| [`russian_apps.dart`](https://github.com/Lemonochka/keqdroid/blob/d73c82c9e557ff9c65cac52edd0f64853ca7f9f3/lib/utils/russian_apps.dart) | Entire file in `d04b225` and 1.2.52 | Rules for Tinkoff, Delivery Club and Wildberries |
| [`zip_piece_download.dart`](https://github.com/Lemonochka/keqdroid/commit/efe4c95ef5f8c93958bc90b86983bb94e0f5a14c) | Entire file in 1.2.52 | The client selects a patch by the installed APK’s SHA-256 |
| [`update_download_notice.dart`](https://github.com/Lemonochka/keqdroid/commit/5516e0da3983fffd57880af1c7d43e4bd85b926c) | Entire file in 1.2.52 | Three command names in the speed test. The handler is empty |
| [`OemAutostart.kt`](https://github.com/Lemonochka/keqdroid/blob/d73c82c9e557ff9c65cac52edd0f64853ca7f9f3/android/app/src/main/kotlin/com/keqdroid/keqdroid/OemAutostart.kt) | Everything after the `package` line in 1.2.52 and 1.3.1 | Eight settings screen names in `VendorAutostart.kt` |

The [file history](checks/history.tsv) lists line numbers and SHA-256 hashes. The current Git history starts on 5 December at `5f3954f`. The two histories have separate roots, so I can compare their files but cannot trace every edit between them. The will repository is private. Readers can reproduce the keqdroid side of the comparison and inspect the distributed packages.

### Where the 86–87% figure comes from

In [§ 2.1](https://gist.github.com/Lemonochka/69ae8afefe17212e4d1994f65bbaef38/45509a5fbeea2f1cb2ed866b58873163e2226b63#21-file-class-and-method-overlap), Lemonochka attributed 215 of 250 Dart files in Android 1.2.52, 210 of 242 in Windows 1.3.14 and 211 of 242 in Linux 1.3.12 to keqdroid. Those counts give the 86–87% range. None of those counts covers the releases of 19 December.

I compared files by content regardless of filename. Of the 162 distinct Dart and Kotlin files across the three releases, none matched an entire file in [ten revisions of keqdroid](checks/references.tsv), including [0.44.1](https://github.com/Lemonochka/keqdroid/releases/tag/v0.44.1).

Consider `OemAutostart.kt`. Its checksum in 1.3.1 already differs from keqdroid’s. Remove the package declaration and every remaining byte matches. A change to one line is enough to hide a match from a whole-file comparison.

<details>
<summary>Source revisions and file counts</summary>

| will release | Commit | Dart under `lib/` and Kotlin under `src/main/` |
|---|---|---:|
| Android 1.3.19 | `5432d0d` | 86 |
| Windows 1.4.14 | `583559d` | 118 |
| macOS 1.4.9 | `a476ff5` | 107 |

The 311 paths refer to 162 distinct Git blobs. In a separate [path comparison](checks/paths.tsv) against three revisions of keqdroid, only `lib/main.dart` matched. The compiled modules contain no `package:will/` prefix, so searching for it no longer yields a file list. This comparison does not recount the classes and methods in § 2.1.

For earlier releases I used source revisions marked 1.2.52 (`db1014a`), 1.3.1 (`ad8e2c6`) and 1.3.18 (`ecbfbd3`). A version number alone cannot tie a commit to the exact APK in the analysis.

</details>

<a name="apk"></a>

## What remains in the APKs

For each Android architecture I compared [265 results](checks/android.tsv) between 1.3.18 and 1.3.19. The checksums of `libapp.so` and `classes.dex` changed. The other 263 results agreed, including which strings from the analysis were present.

Take the Wildberries rule. Version 1.3.1 looked for the prefix `com.wildberries.`. Neither new APK contains that literal, yet the rule survives. Since `90b683a`, the client splits the package name at each dot and looks up `wildberries` in a list for `com`.

<details>
<summary>Five changes in § 2.2 after keqdroid switched to AGPLv3</summary>

[Section 2.2](https://gist.github.com/Lemonochka/69ae8afefe17212e4d1994f65bbaef38/45509a5fbeea2f1cb2ed866b58873163e2226b63#22-direct-copying-of-post-agpl-30-only-commits) identifies a keqdroid commit for each change. The [results for both APKs](checks/results.tsv) list each module separately.

**[Update downloads](https://github.com/Lemonochka/keqdroid/commit/efe4c95ef5f8c93958bc90b86983bb94e0f5a14c).** By 21 November (`94a4a4d`), will tried a patch first and fell back to downloading individual pieces. It selected a patch by `fromSha256` and applied it with `FileByFileV1DeltaApplier`. In 1.3.1, 1.3.18 and 1.3.19, `zip_piece_download.dart` is absent at its old path. In 1.3.19, the fallback is a full APK download. The search found none of the four names or eight error message fragments from the old downloader.

**[Notifications](https://github.com/Lemonochka/keqdroid/commit/5516e0da3983fffd57880af1c7d43e4bd85b926c).** In 1.2.52 the speed test sent commands to Android. A snapshot from 6 December (`9d58879`) already has an empty function. Three calls remain in `speedtest_page.dart` in 1.3.19. None sends a command to Android. This is the entire handler on line 79.

```dart
Future<void> _background(String method, [Map<String, Object?>? args]) async {}
```

**[CPU core selection](https://github.com/Lemonochka/keqdroid/commit/fef648201a6863b4840b59ed99087af66e9bb15f).** Version 1.2.52 declared `nativeAvoidEfficiencyCores` in `NativeHelper.kt`. Neither new APK contains that name, `avoidEfficiencyCores`, `cpuinfo_max_freq` or `sched_setaffinity`.

**[VPN tile](https://github.com/Lemonochka/keqdroid/commit/4a789806cf77f4cbe35bd22fbede718faa45dd4d).** Both clients check whether the service started after a 2.5-second delay. The keqdroid code and will 1.2.52 compared the times when the command was sent and received. In 1.3.19, the client records a failure if the service is still `STOPPED` at least two seconds after the request. Both `classes.dex` files contain `service never got the start after tile tap`.

**[Sharing a log](https://github.com/Lemonochka/keqdroid/commit/6a92a86ed0457362a8a92f4a7d267f5ff9bb500f).** The Russian label “Отправить журнал файлом” remains. [keqdroid 0.44.1](https://github.com/Lemonochka/keqdroid/blob/7b859089550b4593df9c64fe750e0ad42d05d89d/lib/services/app_log_service.dart#L97-L137) reads the logs in sequence. Since `90b683a`, will has issued three requests concurrently. In a [clipboard test](checks/report_test.dart), 1.3.1 copied the process exit data it had fetched when the screen opened. Version 1.3.19 requested fresh data. Copy and share both call `_all()`. The test does not open the system share sheet.

</details>

<details>
<summary>Tracing one line from 5 November to all three releases</summary>

Both APKs contain all nine configuration examples in [§ 6.2](https://gist.github.com/Lemonochka/69ae8afefe17212e4d1994f65bbaef38/45509a5fbeea2f1cb2ed866b58873163e2226b63#62-continued-keqdroid-code-and-string-overlap-under-obfuscation). One is `mldsa65Verify`. The [keqdroid configuration generator](https://github.com/Lemonochka/keqdroid/blob/7b859089550b4593df9c64fe750e0ad42d05d89d/lib/utils/config_gen.dart#L2588-L2596) assigns `pqv` to this field. The shoes adapter in will rejects a configuration if the field has a value.

```dart
if ((reality['mldsa65Verify'] ?? '').toString().isNotEmpty) throw ShoesUnsupported('reality mldsa65');
```

This check appears in `lib/utils/shoes_config.dart` on 5 November (`1d7227b`, line 194) and in 1.2.52 (321). It is already present in `lib/core/shoes_config.dart` at the new root `5f3954f` (358). In the 19 December releases it appears on line 393 in Android and macOS and line 400 in Windows. Each [matching_lines_sha256 entry](checks/history.tsv) has the same hash starting with `df5b20b`. This establishes when the line was present in will. It cannot identify the original author.

</details>

<details>
<summary>Autostart, internal names and Russian text</summary>

The 20 autostart strings in [§ 6.2](https://gist.github.com/Lemonochka/69ae8afefe17212e4d1994f65bbaef38/45509a5fbeea2f1cb2ed866b58873163e2226b63#62-continued-keqdroid-code-and-string-overlap-under-obfuscation) include commands such as `appDetails`. I checked the [11 Android class names](https://github.com/Lemonochka/keqdroid/blob/7b859089550b4593df9c64fe750e0ad42d05d89d/android/app/src/main/kotlin/com/keqdroid/keqdroid/OemAutostart.kt#L17-L54) separately. All 11 occurred in 1.3.1. Eight remain in each new APK. Since 14 December (`39140b6`) the app has looked up a settings screen using `resolveActivity` with `MATCH_DEFAULT_ONLY`.

The DEX files still contain `QuickConnectActivity`, `native.log`, `/proc/self/fd`, `172.19.0.1` and `172.19.0.2`. I also checked the [migration and component names](https://gist.github.com/Lemonochka/69ae8afefe17212e4d1994f65bbaef38/45509a5fbeea2f1cb2ed866b58873163e2226b63#23-leftover-internal-identifiers-and-migration-code). The search found no `LegacyNames`, `keqdis_`, `keqtun0`, `libxray.so` or `libmihomo.so` in the APK modules. The Windows modules tested contain neither `keqrnel.exe` nor `ApplySystemProxy`. The [full results](checks/results.tsv) include hits and misses.

For 1.3.1 the analysis reports 230 matches out of 624 strings, including templates. I used [four translation files](checks/translations.tsv), removed duplicates and templates containing `{`, and kept strings of at least 12 characters containing Cyrillic text. Of the 685 phrases, 86 appeared in each APK, 92 in Windows and 85 in macOS. A match can be part of a longer string. The two counts use different lists, so subtracting 86 from 230 would not tell us how many labels changed.

The [list of matches](checks/phrases.tsv) gives translation keys and phrase lengths. For instance, `settingsPingKeepAlive` corresponds to “Мерить по прогретому соединению”.

</details>

### Why the colors match

I used keqdroid themes in the will interface. Ten themes in `palettes.dart` on 6 December (`51f7d1b`) have the same names, identifiers and seed colors as in [0.33.0](https://github.com/Lemonochka/keqdroid/blob/d73c82c9e557ff9c65cac52edd0f64853ca7f9f3/lib/app/app.dart). Only Sakura differs when compared with [0.44.1](https://github.com/Lemonochka/keqdroid/blob/7b859089550b4593df9c64fe750e0ad42d05d89d/lib/app/app.dart#L157-L186).

<p align="center"><img src="assets/palettes.svg" width="720" alt="Sakura uses #FF8FB8 in will and keqdroid 0.33.0, and #E974A4 in keqdroid 0.44.1. The other nine colors match."></p>

Three [font files](checks/fonts.tsv) also match. Comfortaa, Montserrat and Rubik identify the [SIL Open Font License](https://openfontlicense.org/). None of the packages examined contains the six shaders listed in [§ 2.3](https://gist.github.com/Lemonochka/69ae8afefe17212e4d1994f65bbaef38/45509a5fbeea2f1cb2ed866b58873163e2226b63#23-leftover-internal-identifiers-and-migration-code).

<a name="licenses"></a>

## What GPLv3 and AGPLv3 require

Visual similarity alone does not violate GPLv3 or AGPLv3. Under [GPLv3 § 0](https://www.gnu.org/licenses/gpl-3.0.html#section0) and [AGPLv3 § 0](https://www.gnu.org/licenses/agpl-3.0.html#section0), the question is whether the application copies or adapts material in a way that requires copyright permission. That applies to graphics as well as code. Neither license sets a percentage threshold for matching files.

**Routing databases.** In [§ 2.3](https://gist.github.com/Lemonochka/69ae8afefe17212e4d1994f65bbaef38/45509a5fbeea2f1cb2ed866b58873163e2226b63#23-leftover-internal-identifiers-and-migration-code), the author compared the files used to route traffic by IP address and domain. Both databases on Android and macOS differ from the reference files in the analysis. Both Windows databases match [the GPLv3 files in keqdroid](https://github.com/Lemonochka/keqdroid/blob/8aace2674b30e45c5a86807c6a9eea4dda9010ca/LICENSE) byte for byte. The [download page](https://dl.steelrat.space/) and the packages include [the source lists, license and build script](https://dl.steelrat.space/will-routing-sources-20261218.zip). I rebuilt `geoip.dat` and `geosite.dat` for the two APKs, Windows ZIP and macOS. [All eight files](checks/rebuild.tsv) matched the distributed copies.

The archive includes `README.txt` with credits and the modification date, and `COPYING` with the GPLv3 text. See [§ 4](https://www.gnu.org/licenses/gpl-3.0.html#section4) and [§ 5](https://www.gnu.org/licenses/gpl-3.0.html#section5).

**Proxy core.** In [§ 3](https://gist.github.com/Lemonochka/69ae8afefe17212e4d1994f65bbaef38/45509a5fbeea2f1cb2ed866b58873163e2226b63#3-proxy-core-provenance-cfalshoes-036-and-gotatun) the author reported missing notices for shoes and gotatun. The [addendum](https://gist.github.com/Lemonochka/69ae8afefe17212e4d1994f65bbaef38/45509a5fbeea2f1cb2ed866b58873163e2226b63#61-core-attribution-added-cfalshoes--gotatun) records that the file appeared in 1.3.1. In the arm64 APK, `libshoes.so` has [the same SHA-256](checks/results.tsv) in 1.3.19 and 1.3.1.

In all four packages, `assets/licenses/will-core.txt` includes Alex Lau’s name, the [full MIT license for shoes](https://github.com/cfal/shoes/blob/9171fb82d89cd9f5c34a7dfd0a3b5dc45157de87/LICENSE), the [gotatun 0.10.2](https://crates.io/crates/gotatun/0.10.2) version number, a source link and an MPL 2.0 notice.

<details>
<summary>Checking the notices and the Windows installer</summary>

[Section 2.4](https://gist.github.com/Lemonochka/69ae8afefe17212e4d1994f65bbaef38/45509a5fbeea2f1cb2ed866b58873163e2226b63#24-license-contradiction-inside-the-binaries) compares `NOTICES.Z` with the `All rights reserved.` string in `will.exe`. The four decompressed `NOTICES.Z` files contain neither the GPLv3 nor the AGPLv3 heading. The Windows ZIP’s `will.exe` lacks that string. The core and routing notices are separate files. The [check](checks/results.tsv) found all 1,073 bytes of the MIT text in `will-core.txt` after normalizing line endings and trimming whitespace around the reference text.

Under [MPL 2.0 § 3.2](https://www.mozilla.org/en-US/MPL/2.0/#distribution-of-executable-form), users need access to the source of the library version distributed. A link to crates.io alone cannot establish that the library was built without modifications.

The [Windows installer](checks/installers.tsv) contained literal matches for seven of eight ZIP components, including both notices and the source archive. This method could not verify the identity of `will-core.exe` itself.

</details>

**Client.** If the new client remains a modified version of keqdroid, [GPLv3 § 5](https://www.gnu.org/licenses/gpl-3.0.html#section5) or [AGPLv3 § 5](https://www.gnu.org/licenses/agpl-3.0.html#section5) applies to the work as a whole. For downloads under [GPLv3 § 6(d)](https://www.gnu.org/licenses/gpl-3.0.html#section6) or [AGPLv3 § 6(d)](https://www.gnu.org/licenses/agpl-3.0.html#section6), recipients must have equivalent access to the corresponding source at no extra charge. The routing archive covers only the databases.

[AGPLv3 § 13](https://www.gnu.org/licenses/agpl-3.0.html#section13) imposes a separate requirement when users interact with a modified program remotely over a network. Connecting to a VPN does not by itself establish that the server runs such a program.

I don’t think the analysis establishes a license violation in the 19 December releases. The shared rules, phrases and parts of the logic are evidence of continuity with earlier versions. They don’t settle whether the keqdroid license applies to the whole client today. A whole-file comparison cannot prove independent development, and releasing an update leaves earlier obligations in place.

<a name="tests"></a>

## Run the checks

[Download the report and scripts](https://github.com/ynowo/will/archive/refs/heads/main.zip) · [Packages and SHA-256](checks/delivery.tsv) · [Results](checks/results.tsv)

<details>
<summary>Inspect one APK or reproduce all 819 measurements</summary>

Create `downloads` in the report directory and put at least one APK there under its original filename. The [verification script](checks/verify.py) checks SHA-256 and skips missing files.

```bash
python3 -I -S checks/verify.py downloads > local.tsv
```

The full check requires macOS, all downloads in the table and [four translations](checks/translations.tsv) saved under the names in the `file` column. Set `AAPT` to the Android SDK `aapt` executable and `CONTENTS` to `will.app/Contents` on the mounted DMG. For the EXE, the script checks only SHA-256.

```bash
python3 -I -S checks/verify.py downloads --arb downloads --aapt "$AAPT" --mac-contents "$CONTENTS" > local.tsv
diff -u checks/results.tsv local.tsv
python3 -I -S checks/compare.py phrases downloads --mac-contents "$CONTENTS" --text
```

The Android comparison also needs both [saved 1.3.18 APKs](checks/delivery-20261218.tsv). The [comparison script](checks/compare.py) checks modules and package contents, excluding the manifest.

```bash
python3 -I -S checks/compare.py android downloads > android.tsv
diff -u checks/android.tsv android.tsv
```

</details>

<details>
<summary>Check file history and rebuild the routing databases</summary>

With a local keqdroid clone containing the relevant commits, the [history script](checks/history.py) reproduces the `keqdroid` rows in [the table](checks/history.tsv). The other rows require access to the private will repository.

```bash
python3 -I -S checks/history.py --keqdroid ../keqdroid > upstream.tsv
python3 -I -S checks/history.py --keqdroid ../keqdroid --will ../will-client --files
```

`file_sha256` covers the whole file. `without_package_sha256` omits the initial Kotlin `package` line. For `matching_lines_sha256`, the script trims each line containing the search string and joins the lines with LF. `absent` indicates a missing path or a missing string within a file.

The routing archive retains the directory names `android-1.3.17`, `windows-1.4.13` and `macos-1.4.8`. Run `python3 -I -S build.py` in each and compare the SHA-256 hashes with the [rebuild results](checks/rebuild.tsv).

</details>
