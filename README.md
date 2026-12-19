<p align="center">
  <a href="./README.md"><img src="assets/ru-active.svg" width="136" alt="Русский"></a>&nbsp;
  <a href="./README.en.md"><img src="assets/en.svg" width="136" alt="English"></a>
</p>

<h1 align="center">will и keqdroid</h1>

<p align="center">Ответ на разбор Lemonochka · 19 декабря 2026 года</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/platforms-dark.svg">
    <img src="assets/platforms.svg" width="556" alt="Android 1.3.19, Windows 1.4.14 и macOS 1.4.9">
  </picture>
</p>

<p align="center">
  <a href="#code">Откуда взялись 86–87%</a> · <a href="#apk">Пять изменений</a> · <a href="#licenses">Лицензии</a> · <a href="#tests">Как проверить</a>
</p>

6 декабря Lemonochka опубликовал [разбор VPN-клиента will][gist]. По его подсчётам, в трёх ранних сборках от 86 до 87% файлов Dart происходили из keqdroid. Автор привёл пять примеров изменений, сделанных после перехода keqdroid на AGPLv3, и поставил вопрос, на каком основании will распространяется без исходников клиента.

18 декабря хостер переслал мне повторную жалобу. По словам заявителя, после предупреждения от 14 декабря на двух доменах по-прежнему можно было скачать APK, нарушающий права авторов keqdroid.

В уведомлении указаны адреса загрузки, но нет номера версии или контрольной суммы APK. Я проверил, какие файлы отдавали эти адреса, и сопоставил их с примерами из разбора.

**Последняя версия Android в разборе — 1.3.1. В день жалобы по ссылкам скачивалась 1.3.18. На следующий день вышла 1.3.19.** Между двумя последними версиями изменился код, но поиск строк из разбора дал одинаковые результаты.

## Какие версии сравниваются

| Дата | Версии will | Источник |
|---|---|---|
| 6 и 8 декабря | Android 1.2.52 и 1.3.1, Windows 1.3.14, Linux 1.3.12 | [Разбор и дополнение к нему][gist] |
| 18 декабря, 19:15 UTC | Android 1.3.18 для arm64 и armv7 | [Ответы двух доменов](checks/requests-20261218.tsv) · [SHA-256 файлов](checks/delivery-20261218.tsv) |
| 19 декабря с 08:05 UTC | Android 1.3.19, Windows 1.4.14, macOS 1.4.9 | [Ленты обновлений](checks/feeds.tsv) · [Файлы и SHA-256](checks/delivery.tsv) |

За две минуты до указанного в уведомлении времени ссылки `/android` и `/tv` на `dl.steelrat.space` и `upl.willpss.cc` вели на 1.3.18. Ответ `206` означает, что сервер отдал запрошенную часть файла. По одному коду ответа нельзя определить версию или содержимое APK.

19 декабря я [проверил прямые ссылки](checks/requests.tsv) на обоих доменах и на `upl.steelrat.space`. Старые адреса APK, EXE, ZIP и DMG из таблицы вернули `404`. По прежней ссылке на Linux AppImage открывалась веб-страница. Linux в дальнейшее сравнение не входит.

По каждой предыдущей жалобе я подал апелляцию. На 19 декабря ответа на две последние апелляции я не получил. Это сведения из переписки с хостером. Переписку я не публикую.

<a name="code"></a>

## Откуда взялись 86–87%

В [§ 2.1][gist] автор восстановил список файлов Dart по путям, которые сохранились в скомпилированном приложении. Затем он подсчитал, сколько файлов из этого списка есть в keqdroid. На Android это 215 из 250 файлов, на Windows — 210 из 242, на Linux — 211 из 242. macOS в эту оценку не входила.

Например, **86% — доля файлов в Android 1.2.52**. Из этой цифры нельзя узнать, сколько строк в них совпадало и какие из этих строк дошли до 1.3.19. В [четырёх нынешних модулях Dart](checks/results.tsv) префикс `package:will/` уже отсутствует. Выдавать другой подсчёт за обновление той же статистики было бы некорректно.

Ранняя версия will основана на [keqdroid 0.33.0][base]. В первом коммите will от 5 ноября файлы `routing_presets.dart` и `russian_apps.dart` побайтно совпадают с этой версией. В тот же день keqdroid [сменил GPLv3 на AGPLv3][switch]. Поэтому для каждого примера ниже имеет значение, когда именно он появился.

<details>
<summary>Какие исходники я сравнил и что можно проверить без доступа к ним</summary>

| Выпуск will | Ревизия | Файлы Dart и Kotlin |
|---|---|---:|
| Android 1.3.19 | `5432d0d` | 86 |
| Windows 1.4.14 | `583559d` | 118 |
| macOS 1.4.9 | `a476ff5` | 107 |

Среди 162 разных файлов после исключения повторов я не нашёл полных побайтных совпадений с [десятью ревизиями keqdroid](checks/references.tsv), включая [0.44.1][latest]. Этот тест пропускает даже замену одной строки. Например, в will 1.3.1 у `OemAutostart.kt` отличалось только имя пакета. После исключения первой строки хеши совпали.

В [истории файлов](checks/history.tsv) есть оба хеша, номера строк и ревизии. Исходники will закрыты. Сторонний читатель может проверить файлы keqdroid и содержимое дистрибутивов. Для повторной проверки строк с пометкой `will` нужен доступ к исходникам. Ветки раннего и нынешнего клиента не имеют общего предка в Git, поэтому я сравнивал содержимое файлов в обеих ветках.

</details>

<a name="apk"></a>

## Пять изменений из § 2.2

Сначала я сравнил Android 1.3.18 и 1.3.19. На каждой архитектуре из [265 проверок](checks/android.tsv) изменились только две контрольные суммы — `libapp.so` и `classes.dex`. Поэтому для каждого из пяти примеров я отдельно сверил исходники и содержимое APK.

### Запуск VPN из быстрых настроек

Ещё [при GPLv3][early] виджет keqdroid ждал 2,5 секунды и запоминал, если система не дала запустить VPN. [19 ноября][tile] изменился способ распознать отказ. Клиент стал сравнивать время отправки команды со временем её приёма службой.

В описании коммита will `ae3e636` от 20 ноября для этой правки прямо указан keqdroid 0.38.5. В will 1.2.52 использовалась та же проверка. В 1.3.19 [плитка](checks/history.tsv) и виджет проверяют состояние службы через 2,5 секунды.

```kotlin
WillVpnService.state.status == WillVpnService.Status.STOPPED &&
    SystemClock.elapsedRealtime() - sentAt >= 2000
```

Разница заметна, если служба приняла команду и сразу остановилась. Прежняя проверка учитывала, что команда дошла. Нынешняя видит остановленную службу и может отметить запуск как неудачный.

В [обоих APK](checks/apk.tsv) сохранились сообщения об отказе после нажатия на плитку и виджет. Вместо `qs_direct_start_blocked_on_v2` из разбора в `classes.dex` есть `direct_start_blocked_on`. Строки `startAcceptedAt` нет. Что именно изменилось в проверке, видно по условию в коде.

### Обновления, уведомления и журнал

| Изменение keqdroid | Что показывает проверка will 1.3.19 |
|---|---|
| [Загрузка APK по частям][zip] | В 1.2.52 файл `zip_piece_download.dart` совпадал целиком. Сейчас клиент подбирает патч по SHA-256 установленного APK и применяет его через `FileByFileV1DeltaApplier`. Если подходящего патча нет, скачивает полный APK. [Классы и сообщения старого загрузчика](checks/results.tsv) в проверенных модулях не найдены. |
| [Уведомление о загрузке][notice] | В исходниках теста скорости остались три вызова. С 6 декабря у обработчика пустое тело. [Поиск по всем записям APK](checks/apk.tsv) не нашёл имён этих команд. |
| [Отправка журнала][log] | Надпись «Отправить журнал файлом» есть в обоих APK. В [keqdroid 0.44.1][logfile] журналы читаются последовательно. В will три запроса выполняются параллельно. [Тест](checks/report_test.dart) проверяет обновление данных при копировании. Отправка использует ту же функцию сбора данных. |

В `speedtest_page.dart` [на строке 79](checks/history.tsv) осталась только сигнатура обработчика уведомлений с пустым телом.

```dart
Future<void> _background(String method, [Map<String, Object?>? args]) async {}
```

### Выбор ядер процессора

В [изменении keqdroid][cpu] есть функция `nativeAvoidEfficiencyCores`. В раннем will её объявление находилось в `NativeHelper.kt`. Поиск по всем 919 записям каждого APK дал одинаковый результат для обеих архитектур.

| Строка | Где она встретилась в 1.3.19 |
|---|---|
| `nativeAvoidEfficiencyCores`, `avoidEfficiencyCores` | Ни в одной записи |
| `sched_setaffinity` | `libflutter.so` |
| `cpuinfo_max_freq` | `libflutter.so` и `libbarhopper_v3.so` |

В `libwill_native.so` нет ни одной из четырёх строк. Совпадение имени системной функции внутри Flutter не связывает её с реализацией keqdroid. [Скрипт проверки](checks/apk.py) сохраняет [путь каждого совпадения](checks/apk.tsv).

## Что ещё совпадает в трёх выпусках

В дополнении от 8 декабря автор перешёл от имён файлов к строкам, которые остаются в приложении после обфускации. По ним можно найти место в исходниках и посмотреть, что именно делает программа.

**Настройки подключения.** Все девять примеров из § 6.2 нашлись в модулях Dart. Например, [генератор keqdroid][gen] записывает значение `pqv` в поле `mldsa65Verify`. В will используется ядро [shoes][mit]. При переводе настроек в его формат will отклоняет конфигурацию с заполненным `mldsa65Verify`.

```dart
if ((reality['mldsa65Verify'] ?? '').toString().isNotEmpty) throw ShoesUnsupported('reality mldsa65');
```

В [истории](checks/history.tsv) эта строка прослеживается с 5 ноября. В Android и macOS она находится на строке 393, в Windows — на строке 400.

**Правила маршрутизации.** В трёх сборках сохранились шесть доменов из [рекламного списка][routes], а также `geosite:ir` и `geoip:ir`. Отдельно проверил [список приложений][apps]. В Android 1.3.1 Wildberries определялся по `com.wildberries.`. Сейчас клиент разбивает имя пакета по точкам и проверяет `wildberries` в списке для `com`. В [модуле приложения](checks/apk.tsv) нашлось только короткое имя. Так поиск по прежнему префиксу пропускает сохранившееся правило.

**Темы.** У десяти тем will совпадают названия, идентификаторы, базовые цвета и порядок с [keqdroid 0.33.0][colors]. При сравнении с [0.44.1][colorsnew] отличается цвет Sakura. Именно поэтому при установлении источника имеет значение старая версия.

<p align="center"><img src="assets/palettes.svg" width="720" alt="У Sakura в will и keqdroid 0.33.0 цвет #FF8FB8, в keqdroid 0.44.1 — #E974A4. Остальные девять цветов совпадают."></p>

<details>
<summary>Русские надписи, шрифты, автозапуск и служебные имена</summary>

В § 6.2 указано 230 совпадений из 624 фраз для 1.3.1, включая шаблоны. Я взял [четыре словаря](checks/translations.tsv), убрал повторы и строки с подстановками, оставил фразы с кириллицей длиной от 12 символов. Получилось 685 фраз. Поиск учитывает вхождения в более длинный текст.

| Где искал | Найдено | Из них встречались в 0.33.0 или последней редакции под GPLv3 |
|---|---:|---:|
| Android, каждый APK | 86 | 85 |
| Windows | 92 | 91 |
| macOS | 85 | 84 |

Во всех случаях оставшаяся фраза — «Отправить журнал файлом». В [таблице](checks/phrases.tsv) ей соответствует ключ `appLogShareFile`. Из-за разных правил отбора разность между 230 и 86 нельзя считать числом заменённых надписей.

В каждом APK есть восемь из [одиннадцати имён экранов автозапуска][oem]. Среди меток журнала встречаются `CRASH_NATIVE` и `LOW_MEMORY`. Такие же названия причин завершения процесса определены в [Android API][android]. В `classes.dex` сохранились `QuickConnectActivity` и `native.log`. [Поиск по модулям](checks/results.tsv) не нашёл `LegacyNames`, `keqdis_` и `keqtun0` в Android, `keqrnel.exe` и `ApplySystemProxy` в Windows.

[Три файла шрифтов](checks/fonts.tsv) Comfortaa, Montserrat и Rubik совпали побайтно. В самих шрифтах указана [SIL Open Font License][ofl]. Шести шейдеров из § 2.3 в проверенных пакетах нет.

</details>

<a name="licenses"></a>

## Что это значит для лицензий

**Геобазы.** В Windows оба файла совпали с [базами keqdroid под GPLv3][db]. Для Android и macOS файлы отличаются. В дистрибутивах и [отдельном архиве][data] есть редактируемые списки, скрипт сборки, указание авторства, дата изменений и текст лицензии. Я заново собрал `geoip.dat` и `geosite.dat` для двух APK, Windows и macOS. [Все восемь файлов](checks/rebuild.tsv) совпали с теми, которые получают пользователи.

**Ядро.** В § 3 автор указал на отсутствие уведомлений о shoes и gotatun. В § 6.1 он отметил, что в 1.3.1 они появились. В обоих APK, Windows ZIP и macOS файл `assets/licenses/will-core.txt` [содержит](checks/results.tsv) имя Alex Lau, [текст MIT для shoes][mit] и ссылку на [gotatun 0.10.2][gotatun] под MPL 2.0. Для проверки [§ 3.2 MPL][mpl] нужна также сверка исходников именно той версии библиотеки, которую собрали.

В [установщике Windows](checks/installers.tsv) побайтно совпали семь из восьми проверенных файлов ZIP, включая `data/app.so`, уведомления и архив геобаз. Для `will-core.exe` побайтное совпадение таким способом не подтверждено. В `will.exe` из ZIP строки `All rights reserved.` из § 2.4 нет. Уведомления для ядра и геобаз хранятся отдельно от `NOTICES.Z`.

**Клиент.** В [§ 0 GPLv3][g0] и [§ 0 AGPLv3][a0] критерием служит копирование или переработка, для которых нужно разрешение правообладателя. Само по себе сходство интерфейса или совпадение цвета не доказывает нарушения. В случае тем есть более конкретное совпадение — сохранилась целая подборка. Охраняется ли такой подбор элементов, тексты лицензий не определяют.

Если в клиенте сохранилась охраняемая переработка keqdroid, [§ 5 GPLv3][g5] или [§ 5 AGPLv3][a5] распространяется на работу в целом. При раздаче через сайт по [§ 6(d) GPLv3][g6] или [§ 6(d) AGPLv3][a6] получателям нужен равноценный доступ к соответствующим исходникам без доплаты. [§ 13 AGPLv3][a13] отдельно касается пользователей, которые взаимодействуют с изменённой программой по сети.

## Вывод по жалобе

Я не считаю, что разбор старых версий доказывает нарушение в выпусках от 19 декабря. В уведомлении нет данных, по которым можно отождествить проверенный заявителем APK с файлом из разбора. А в самом разборе последняя проверенная версия Android — 1.3.1.

Для Android 1.3.19 существеннее всего пример с плиткой и виджетом. История подтверждает перенос прежнего решения, а сравнение кода показывает, как изменилась сама проверка. К Windows 1.4.14 и macOS 1.4.9 этот пример с Android не относится. На всех трёх платформах остаётся общий вопрос об охране подборок тем и правил.

Исходники геобаз доступны для каждого выпуска. Исходники клиента закрыты. Если условия лицензии распространяются на клиент целиком, публикации одних геобаз недостаточно.

<a name="tests"></a>

## Как повторить проверку

[Скачать отчёт со скриптами](https://github.com/ynowo/will/archive/refs/heads/main.zip) · [Дистрибутивы и SHA-256](checks/delivery.tsv) · [Результаты](checks/results.tsv)

<details>
<summary>Проверить один APK или повторить все 819 измерений</summary>

В корне отчёта создайте `downloads` и положите туда хотя бы один APK с исходным именем. [Скрипт](checks/verify.py) сверяет SHA-256 и пропускает отсутствующие файлы.

```bash
python3 -I -S checks/verify.py downloads > local.tsv
```

Для проверки всех записей нужны оба APK 1.3.19. [Отдельный скрипт](checks/apk.py) сверяет SHA-256 каждого файла и ищет строки в UTF-8 и UTF-16LE в каждой распакованной записи.

```bash
python3 -I -S checks/apk.py downloads > apk.tsv
diff -u checks/apk.tsv apk.tsv
```

Для полной проверки нужны все файлы из таблицы, [четыре перевода](checks/translations.tsv) под именами из столбца `file` и macOS. Задайте `AAPT` как путь к `aapt` из Android SDK, а `CONTENTS` как путь к `will.app/Contents` на подключённом DMG. Для EXE скрипт проверяет только SHA-256.

```bash
python3 -I -S checks/verify.py downloads --arb downloads --aapt "$AAPT" --mac-contents "$CONTENTS" > local.tsv
diff -u checks/results.tsv local.tsv
python3 -I -S checks/compare.py phrases downloads --mac-contents "$CONTENTS" --text
```

Для сопоставления Android нужны также оба [сохранённых APK 1.3.18](checks/delivery-20261218.tsv). В [сравнение](checks/compare.py) входят результаты поиска в модулях и файлах пакета без манифеста.

```bash
python3 -I -S checks/compare.py android downloads > android.tsv
diff -u checks/android.tsv android.tsv
```

</details>

<details>
<summary>Сверить историю файлов и собрать геобазы</summary>

Из локального клона keqdroid с нужными коммитами [скрипт истории](checks/history.py) воспроизводит строки `keqdroid` из [таблицы](checks/history.tsv). Для остальных строк нужен доступ к закрытому Git will.

```bash
python3 -I -S checks/history.py --keqdroid ../keqdroid > upstream.tsv
python3 -I -S checks/history.py --keqdroid ../keqdroid --will ../will-client --files
```

`file_sha256` относится ко всему файлу, `without_package_sha256` исключает первую строку Kotlin с `package`. Для `matching_lines_sha256` скрипт берёт все строки с указанным текстом, убирает пробелы по краям и соединяет строки через LF. `absent` означает отсутствие файла по указанному пути или текста в этом файле.

В архиве геобаз сохранены названия каталогов `android-1.3.17`, `windows-1.4.13` и `macos-1.4.8`. В каждом запустите `python3 -I -S build.py` и сверьте SHA-256 с [таблицей сборки](checks/rebuild.tsv).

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
