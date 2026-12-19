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
  <a href="#code">The 86–87% figure</a> · <a href="#apk">Five changes</a> · <a href="#licenses">Licenses</a> · <a href="#tests">Run the checks</a>
</p>

On 6 December, Lemonochka published [an analysis of the will VPN client][gist]. He attributed 86–87% of the Dart files in three early builds to keqdroid. He identified five changes made after keqdroid switched to AGPLv3 and asked how will could be distributed without providing the client source.

On 18 December my hosting provider forwarded a second complaint. According to the complainant, two domains were still offering an APK that infringed the rights of the authors of keqdroid despite a warning on 14 December.

The notice listed download addresses but gave no version number or checksum for the APK. I checked which files those addresses served and compared them with the examples in the analysis.

**The last Android version in the analysis was 1.3.1. The links served 1.3.18 on the day of the complaint. Version 1.3.19 came out the next day.** The code changed between the latter two releases, but searches for the strings in the analysis gave the same results.

## Versions compared

| Date | Versions | Evidence |
|---|---|---|
| 6 and 8 December | Android 1.2.52 and 1.3.1, Windows 1.3.14, Linux 1.3.12 | [Original analysis and addendum][gist] |
| 18 December, 19:15 UTC | Android 1.3.18 for arm64 and armv7 | [Responses from both domains](checks/requests-20261218.tsv) · [File hashes](checks/delivery-20261218.tsv) |
| 19 December, from 08:05 UTC | Android 1.3.19, Windows 1.4.14, macOS 1.4.9 | [Update feeds](checks/feeds.tsv) · [Downloads and SHA-256](checks/delivery.tsv) |

Two minutes before the time on the notice, `/android` and `/tv` on `dl.steelrat.space` and `upl.willpss.cc` pointed to 1.3.18. An HTTP `206` response means the server returned the requested portion of a file. The status code alone tells us nothing about the APK version or its contents.

On 19 December I [checked the direct links](checks/requests.tsv) on both domains and on `upl.steelrat.space`. The old APK, EXE, ZIP and DMG paths listed in the table returned `404`. The former Linux AppImage link led to a web page. The rest of this comparison covers Android, Windows and macOS.

I appealed the previous complaints. As of 19 December I had received no reply to the last two appeals. This account is based on my private correspondence with the hosting provider.

<a name="code"></a>

## What did the 86–87% measure?

In [§ 2.1][gist], Lemonochka counted the Dart files he attributed to keqdroid using paths preserved in the compiled application. He counted 215 of 250 files on Android, 210 of 242 on Windows and 211 of 242 on Linux. That table contains no macOS figures.

For example, **86% is the share of files in Android 1.2.52**. The figure tells us neither how many lines matched nor how many survived in 1.3.19. The [four current Dart modules](checks/results.tsv) no longer contain the `package:will/` prefix. A different count would not be an update to the same statistic.

The history of individual files gives a clearer picture. An early version of will was based on [keqdroid 0.33.0][base]. In the first will commit on 5 November, `routing_presets.dart` and `russian_apps.dart` matched that release byte for byte. The same day, keqdroid [switched from GPLv3 to AGPLv3][switch]. The dates of the individual changes matter for that reason.

<details>
<summary>Which sources I compared and what readers can verify</summary>

| Release | Revision | Dart and Kotlin files |
|---|---|---:|
| Android 1.3.19 | `5432d0d` | 86 |
| Windows 1.4.14 | `583559d` | 118 |
| macOS 1.4.9 | `a476ff5` | 107 |

After removing duplicates, I compared 162 distinct files with [ten keqdroid revisions](checks/references.tsv), including [0.44.1][latest]. No entire file matched byte for byte. A single edited line is enough to defeat this test. For instance, in will 1.3.1 only the package name in `OemAutostart.kt` differed. Removing the first line made the hashes identical.

The [file history](checks/history.tsv) includes both hashes, line numbers and revisions. The will source is private. Readers can independently check keqdroid files and the distributed packages. Reproducing the rows marked `will` requires source access. The old and current will branches have no common ancestor in Git, so I compared their file contents directly.

</details>

<a name="apk"></a>

## The five changes in § 2.2

I compared Android 1.3.18 with 1.3.19 first. For each architecture, only two of the [265 measurements](checks/android.tsv) changed, the hashes of `libapp.so` and `classes.dex`. For each of the five examples, I checked both the source and the APK contents.

### Starting the VPN from Quick Settings

While keqdroid was still [under GPLv3][early], its widget waited 2.5 seconds and remembered if the system blocked the VPN from starting. On [19 November][tile], keqdroid changed how it detected a failure. It compared the time the command was sent with the time the service received it.

The message for will commit `ae3e636` on 20 November explicitly credits keqdroid 0.38.5 for this change. The same check was present in will 1.2.52. In 1.3.19 the [Quick Settings tile](checks/history.tsv) and the widget use the following condition.

```kotlin
WillVpnService.state.status == WillVpnService.Status.STOPPED &&
    SystemClock.elapsedRealtime() - sentAt >= 2000
```

Consider a service that receives the command and immediately stops. The earlier check could tell that the command had arrived. The current check sees a stopped service and may record a failed start.

[Both APKs](checks/apk.tsv) still contain log messages about failed starts from the tile and widget. The DEX files contain `direct_start_blocked_on` instead of `qs_direct_start_blocked_on_v2`, and the string `startAcceptedAt` is absent. The condition in the source shows how the check changed.

### Updates, notifications and logs

| Change in keqdroid | Findings in will 1.3.19 |
|---|---|
| [Downloading APKs in pieces][zip] | In 1.2.52 the entire `zip_piece_download.dart` file matched. The app now selects a patch using the installed APK’s SHA-256 and applies it with `FileByFileV1DeltaApplier`. If no patch matches, it downloads the full APK. The [old class names and error messages](checks/results.tsv) were absent from the modules checked. |
| [Download notification][notice] | Three calls remain in the speed test source. The handler has had an empty body since 6 December. [A search of every APK entry](checks/apk.tsv) found none of the three command names. |
| [Sharing a log file][log] | Both APKs contain the Russian label “Отправить журнал файлом”. [keqdroid 0.44.1][logfile] reads logs sequentially. In will, three requests run in parallel. The [test](checks/report_test.dart) checks that copying refreshes the data. Sharing uses the same function to collect the logs. |

The entire notification handler in `speedtest_page.dart` fits on [line 79](checks/history.tsv).

```dart
Future<void> _background(String method, [Map<String, Object?>? args]) async {}
```

### CPU affinity

The [keqdroid change][cpu] includes a function called `nativeAvoidEfficiencyCores`. An early will version declared it in `NativeHelper.kt`. Searching all 919 entries in each APK gave the same results on both architectures.

| String | Where it appears in 1.3.19 |
|---|---|
| `nativeAvoidEfficiencyCores`, `avoidEfficiencyCores` | No entries |
| `sched_setaffinity` | `libflutter.so` |
| `cpuinfo_max_freq` | `libflutter.so` and `libbarhopper_v3.so` |

None of the four strings occurs in `libwill_native.so`. A system function name inside Flutter does not identify the keqdroid implementation. The [script](checks/apk.py) records the [path of each match](checks/apk.tsv).

## Other matches across the three releases

The 8 December addendum examined strings that survive obfuscation. A string can point to a place in the source where we can check what the program actually does.

**Connection settings.** All nine examples from § 6.2 occur in the Dart modules. For example, the [keqdroid generator][gen] writes `pqv` into `mldsa65Verify`. The will client uses [shoes][mit] as its core. When translating settings into its format, will rejects a configuration if `mldsa65Verify` is populated.

```dart
if ((reality['mldsa65Verify'] ?? '').toString().isNotEmpty) throw ShoesUnsupported('reality mldsa65');
```

The [file history](checks/history.tsv) traces this line back to 5 November. It appears at line 393 on Android and macOS and line 400 on Windows.

**Routing rules.** All three releases retain six domains from the [advertising list][routes] as well as `geosite:ir` and `geoip:ir`. I also checked the [application list][apps]. Android 1.3.1 identified Wildberries by the prefix `com.wildberries.`. The client now splits the package name at each dot and checks for `wildberries` in a list for `com`. The [application module](checks/apk.tsv) contains the shorter name. A search for the original prefix would miss this rule.

**Themes.** Ten themes in will match [keqdroid 0.33.0][colors] in name, identifier, base colour and order. Compared with [0.44.1][colorsnew], the colour of Sakura differs. This is why the earlier release matters when tracing the source of the collection.

<p align="center"><img src="assets/palettes.svg" width="720" alt="Sakura uses #FF8FB8 in will and keqdroid 0.33.0, and #E974A4 in keqdroid 0.44.1. The other nine colors match."></p>

<details>
<summary>Russian labels, fonts, autostart and internal identifiers</summary>

Section 6.2 reports 230 matches among 624 strings in 1.3.1, including templates. I took [four translation files](checks/translations.tsv), removed duplicates and placeholders and kept strings of at least 12 characters containing Cyrillic text. That left 685 strings. The search also counts matches within longer text.

| Module | Found | Also present in 0.33.0 or the last GPLv3 revision |
|---|---:|---:|
| Android, each APK | 86 | 85 |
| Windows | 92 | 91 |
| macOS | 85 | 84 |

The one remaining string in each case is “Отправить журнал файлом”, listed under `appLogShareFile` in the [match table](checks/phrases.tsv). Because the selection criteria differ, subtracting 86 from 230 would not give the number of labels that changed.

Each APK contains eight of the [eleven autostart activity names][oem]. Log labels include `CRASH_NATIVE` and `LOW_MEMORY`, both names of exit reasons in the [Android API][android]. `QuickConnectActivity` and `native.log` are still present in `classes.dex`. The [module search](checks/results.tsv) found no `LegacyNames`, `keqdis_` or `keqtun0` on Android and no `keqrnel.exe` or `ApplySystemProxy` on Windows.

[Three font files](checks/fonts.tsv), Comfortaa, Montserrat and Rubik, matched byte for byte. The fonts identify the [SIL Open Font License][ofl]. The packages checked did not contain the six shaders listed in § 2.3.

</details>

<a name="licenses"></a>

## Which license terms apply?

**Routing databases.** Both Windows files match the [keqdroid databases under GPLv3][db]. The Android and macOS files differ. The packages and the [separate archive][data] include editable lists, a build script, attribution, the date of the changes and the license. I rebuilt `geoip.dat` and `geosite.dat` for both APKs, Windows and macOS. [All eight files](checks/rebuild.tsv) matched the distributed copies byte for byte.

**Core.** Section 3 noted missing notices for shoes and gotatun. Section 6.1 acknowledged their addition in 1.3.1. In both APKs, the Windows ZIP and the macOS app, `assets/licenses/will-core.txt` [contains](checks/results.tsv) Alex Lau’s name, the [MIT license for shoes][mit] and a link to [gotatun 0.10.2][gotatun] under MPL 2.0. Checking [MPL § 3.2][mpl] also requires confirming that the source corresponds to the library actually built.

Seven of the eight ZIP components checked matched inside the [Windows installer](checks/installers.tsv), including `data/app.so`, the notices and the database source archive. This method did not confirm a byte-for-byte match for `will-core.exe`. The `will.exe` file in the ZIP contains no `All rights reserved.` string cited in § 2.4. The notices for the core and routing databases are separate from `NOTICES.Z`.

**Client.** [GPLv3 § 0][g0] and [AGPLv3 § 0][a0] refer to copying or adaptation that requires copyright permission. A similar interface or a matching colour alone does not establish a violation. Here, the same set of themes appears in the same order. Whether that selection is protected is a question the licenses themselves do not answer.

If the client retains a protected adaptation of keqdroid, [GPLv3 § 5][g5] or [AGPLv3 § 5][a5] applies to the work as a whole. For downloads distributed under [GPLv3 § 6(d)][g6] or [AGPLv3 § 6(d)][a6], recipients must have equivalent access to the corresponding source at no additional charge. [AGPLv3 § 13][a13] separately addresses users interacting with a modified program over a network.

## My conclusion on the complaint

I do not think the analysis of earlier versions establishes a violation in the 19 December releases. The notice gives no way to match the APK the complainant checked to a file in the analysis. The last Android release the analysis examined was 1.3.1.

For Android 1.3.19, the most relevant example is the tile and widget. The history documents the origin of the earlier implementation, and the code shows how the check changed. Windows 1.4.14 and macOS 1.4.9 do not run that Android code. Whether the selection of themes and rules is protected remains relevant to all three platforms.

The routing database sources are available for each release. The client source is private. If the license covers the client as a whole, publishing the database sources alone would not meet that obligation.

<a name="tests"></a>

## Run the checks

[Download the report and scripts](https://github.com/ynowo/will/archive/refs/heads/main.zip) · [Packages and SHA-256](checks/delivery.tsv) · [Results](checks/results.tsv)

<details>
<summary>Inspect one APK or reproduce all 819 measurements</summary>

Create `downloads` in the report directory and put at least one APK there under its original filename. The [verification script](checks/verify.py) checks SHA-256 and skips missing files.

```bash
python3 -I -S checks/verify.py downloads > local.tsv
```

To inspect every entry, use both 1.3.19 APKs. The [additional script](checks/apk.py) checks the SHA-256 of each file and searches each decompressed entry for UTF-8 and UTF-16LE strings.

```bash
python3 -I -S checks/apk.py downloads > apk.tsv
diff -u checks/apk.tsv apk.tsv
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

[gist]: https://gist.github.com/Lemonochka/69ae8afefe17212e4d1994f65bbaef38/45509a5fbeea2f1cb2ed866b58873163e2226b63
[base]: https://github.com/Lemonochka/keqdroid/blob/d73c82c9e557ff9c65cac52edd0f64853ca7f9f3/LICENSE
[switch]: https://github.com/Lemonochka/keqdroid/commit/dbcd733cd127279757da4e530ea7bf19574b8c83
[latest]: https://github.com/Lemonochka/keqdroid/releases/tag/v0.44.1
[early]: https://github.com/Lemonochka/keqdroid/blob/8deb8b91602069f7b07ae779d3e800df8c4c4d7b/android/app/src/main/kotlin/com/keqdroid/keqdroid/HomeWidget.kt#L215-L235
[tile]: https://github.com/Lemonochka/keqdroid/commit/4a789806cf77f4cbe35bd22fbede718faa45dd4d
[zip]: https://github.com/Lemonochka/keqdroid/commit/efe4c95ef5f8c93958bc90b86983bb94e0f5a14c
[notice]: https://github.com/Lemonochka/keqdroid/commit/5516e0da3983fffd57880af1c7d43e4bd85b926c
[log]: https://github.com/Lemonochka/keqdroid/commit/6a92a86ed0457362a8a92f4a7d267f5ff9bb500f
[logfile]: https://github.com/Lemonochka/keqdroid/blob/7b859089550b4593df9c64fe750e0ad42d05d89d/lib/services/app_log_service.dart#L97-L137
[cpu]: https://github.com/Lemonochka/keqdroid/commit/fef648201a6863b4840b59ed99087af66e9bb15f
[gen]: https://github.com/Lemonochka/keqdroid/blob/7b859089550b4593df9c64fe750e0ad42d05d89d/lib/utils/config_gen.dart#L2588-L2596
[mit]: https://github.com/cfal/shoes/blob/9171fb82d89cd9f5c34a7dfd0a3b5dc45157de87/LICENSE
[routes]: https://github.com/Lemonochka/keqdroid/blob/d73c82c9e557ff9c65cac52edd0f64853ca7f9f3/lib/utils/routing_presets.dart#L40-L59
[apps]: https://github.com/Lemonochka/keqdroid/blob/d73c82c9e557ff9c65cac52edd0f64853ca7f9f3/lib/utils/russian_apps.dart
[colors]: https://github.com/Lemonochka/keqdroid/blob/d73c82c9e557ff9c65cac52edd0f64853ca7f9f3/lib/app/app.dart#L142-L174
[colorsnew]: https://github.com/Lemonochka/keqdroid/blob/7b859089550b4593df9c64fe750e0ad42d05d89d/lib/app/app.dart#L157-L186
[oem]: https://github.com/Lemonochka/keqdroid/blob/7b859089550b4593df9c64fe750e0ad42d05d89d/android/app/src/main/kotlin/com/keqdroid/keqdroid/OemAutostart.kt#L17-L54
[android]: https://developer.android.com/reference/android/app/ApplicationExitInfo
[ofl]: https://openfontlicense.org/
[db]: https://github.com/Lemonochka/keqdroid/blob/8aace2674b30e45c5a86807c6a9eea4dda9010ca/LICENSE
[data]: https://dl.steelrat.space/will-routing-sources-20261218.zip
[gotatun]: https://crates.io/crates/gotatun/0.10.2
[mpl]: https://www.mozilla.org/en-US/MPL/2.0/#distribution-of-executable-form
[g0]: https://www.gnu.org/licenses/gpl-3.0.html#section0
[a0]: https://www.gnu.org/licenses/agpl-3.0.html#section0
[g5]: https://www.gnu.org/licenses/gpl-3.0.html#section5
[a5]: https://www.gnu.org/licenses/agpl-3.0.html#section5
[g6]: https://www.gnu.org/licenses/gpl-3.0.html#section6
[a6]: https://www.gnu.org/licenses/agpl-3.0.html#section6
[a13]: https://www.gnu.org/licenses/agpl-3.0.html#section13
