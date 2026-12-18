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
  <a href="#code">История кода</a> · <a href="#apk">Сравнение APK</a> · <a href="#licenses">Лицензии</a> · <a href="#tests">Как проверить</a>
</p>

6 декабря Lemonochka опубликовал [разбор VPN-клиента will](https://gist.github.com/Lemonochka/69ae8afefe17212e4d1994f65bbaef38/45509a5fbeea2f1cb2ed866b58873163e2226b63). Он нашёл в старых сборках код keqdroid и поставил вопрос, на каком основании will распространяется без исходников клиента. 18 декабря хостер переслал мне повторную жалобу на раздачу APK.

В разборе указаны Android 1.2.52 и [1.3.1](https://gist.github.com/Lemonochka/69ae8afefe17212e4d1994f65bbaef38/45509a5fbeea2f1cb2ed866b58873163e2226b63#62-сохранение-кода-и-текстов-keqdroid-под-обфускацией). В день жалобы по ссылкам для Android скачивалась 1.3.18. В уведомлении нет номера версии или контрольной суммы, по которой можно было бы установить, какой APK проверял заявитель.

19 декабря вышла 1.3.19. Я сравнил её с 1.3.18 и проверил примеры из разбора на новых выпусках для всех трёх платформ. **Оценка в 86–87% относится к старым сборкам.** Чтобы понять, что осталось от кода keqdroid, я проследил историю конкретных файлов.

<details>
<summary>Жалобы, апелляции и проверка ссылок 18 и 19 декабря</summary>

В уведомлении от 18 декабря, 19:17 UTC, упоминаются предупреждение от 14 декабря и два домена. Кто отправил жалобу, из уведомления неясно. Я обжаловал все предыдущие жалобы. На 19 декабря две последние апелляции оставались без ответа.

В 19:15 UTC ссылки `/android` и `/tv` на `dl.steelrat.space` и `upl.willpss.cc` [вели на два APK 1.3.18](checks/requests-20261218.tsv). Для проверки ссылок я запросил по 16 байт. [Контрольные суммы полных файлов](checks/delivery-20261218.tsv) записаны отдельно.

19 декабря в 08:05 UTC обновились [ленты загрузки](checks/feeds.tsv). При [повторной проверке](checks/requests.tsv) на этих доменах и на `upl.steelrat.space` прямые ссылки на предыдущие APK, ZIP, EXE и DMG вернули `404`. По старому адресу Linux AppImage открывалась веб-страница.

</details>

<a name="code"></a>

## Откуда в will код keqdroid

Основой ранней версии will стал [keqdroid 0.33.0](https://github.com/Lemonochka/keqdroid/blob/d73c82c9e557ff9c65cac52edd0f64853ca7f9f3/LICENSE). Это указано в первом коммите `d04b225` от 5 ноября. В нём два файла с правилами маршрутизации и списком приложений совпадают с keqdroid до последнего байта. Позже в will попали и изменения, которые keqdroid уже распространял под [AGPLv3](https://github.com/Lemonochka/keqdroid/blob/efe4c95ef5f8c93958bc90b86983bb94e0f5a14c/LICENSE).

| Файл в keqdroid | Где совпал в will | Что осталось в Android 1.3.19 |
|---|---|---|
| [`routing_presets.dart`](https://github.com/Lemonochka/keqdroid/blob/d73c82c9e557ff9c65cac52edd0f64853ca7f9f3/lib/utils/routing_presets.dart#L40-L59) | `d04b225`, весь файл | Шесть рекламных доменов из разбора и правила для Ирана в `routing.dart` |
| [`russian_apps.dart`](https://github.com/Lemonochka/keqdroid/blob/d73c82c9e557ff9c65cac52edd0f64853ca7f9f3/lib/utils/russian_apps.dart) | `d04b225` и 1.2.52, весь файл | Правила для Тинькофф, Delivery Club и Wildberries |
| [`zip_piece_download.dart`](https://github.com/Lemonochka/keqdroid/commit/efe4c95ef5f8c93958bc90b86983bb94e0f5a14c) | 1.2.52, весь файл | Клиент выбирает патч по SHA-256 установленного APK |
| [`update_download_notice.dart`](https://github.com/Lemonochka/keqdroid/commit/5516e0da3983fffd57880af1c7d43e4bd85b926c) | 1.2.52, весь файл | Три имени команд в коде теста скорости. Обработчик пуст |
| [`OemAutostart.kt`](https://github.com/Lemonochka/keqdroid/blob/d73c82c9e557ff9c65cac52edd0f64853ca7f9f3/android/app/src/main/kotlin/com/keqdroid/keqdroid/OemAutostart.kt) | 1.2.52 и 1.3.1, всё после первой строки `package` | В `VendorAutostart.kt` остались восемь имён экранов настроек |

[История файлов](checks/history.tsv) содержит номера строк и SHA-256. У двух веток will нет общего предка в Git. Первый коммит новой ветки — `5f3954f` от 5 декабря. Содержимое файлов можно сравнить напрямую, но проследить каждую правку между ветками по коммитам нельзя. Исходники will закрыты. Публично можно повторить сравнение со стороны keqdroid и проверить готовые сборки.

### Что означают 86–87%

В [§ 2.1](https://gist.github.com/Lemonochka/69ae8afefe17212e4d1994f65bbaef38/45509a5fbeea2f1cb2ed866b58873163e2226b63#21-доля-совпадающих-файлов-классов-и-методов) Lemonochka отнёс к keqdroid 215 из 250 файлов Dart в Android 1.2.52, 210 из 242 в Windows 1.3.14 и 211 из 242 в Linux 1.3.12. Так получились 86–87%. Переносить эту оценку на выпуски от 19 декабря оснований нет.

Я сравнил содержимое файлов независимо от названия. Среди 162 разных файлов Dart и Kotlin в трёх выпусках нет ни одного, который целиком совпал бы с файлом из [десяти ревизий keqdroid](checks/references.tsv), включая [0.44.1](https://github.com/Lemonochka/keqdroid/releases/tag/v0.44.1).

Предел такого сравнения хорошо виден на `OemAutostart.kt`. Уже в 1.3.1 у него другая контрольная сумма. Если убрать строку с именем пакета, весь остальной файл совпадёт. Для расхождения контрольных сумм хватило одной строки.

<details>
<summary>Какие исходники вошли в подсчёт</summary>

| Версия will | Коммит | Dart в `lib/` и Kotlin в `src/main/` |
|---|---|---:|
| Android 1.3.19 | `5432d0d` | 86 |
| Windows 1.4.14 | `583559d` | 118 |
| macOS 1.4.9 | `a476ff5` | 107 |

На 311 путей приходится 162 разных объекта Git. При [сравнении путей](checks/paths.tsv) с тремя ревизиями keqdroid совпал только `lib/main.dart`. В скомпилированных модулях строка `package:will/` отсутствует. Поиск по ней теперь не даёт списка файлов. Классы и методы из § 2.1 здесь не пересчитывались.

Для старых версий я взял исходники с номерами 1.2.52 (`db1014a`), 1.3.1 (`ad8e2c6`) и 1.3.18 (`ecbfbd3`). Совпадение номера версии само по себе не связывает коммит с конкретным APK из разбора.

</details>

<a name="apk"></a>

## Что осталось в APK

Для каждого из двух вариантов Android я [сопоставил 265 результатов](checks/android.tsv) в 1.3.18 и 1.3.19. Изменились контрольные суммы `libapp.so` и `classes.dex`. Остальные 263 результата совпали. В частности, в обеих версиях нашлись одни и те же строки из разбора.

В 1.3.1 клиент узнавал приложения Wildberries по префиксу `com.wildberries.`. В обоих новых APK такой строки целиком нет, хотя правило осталось в коде. С коммита `90b683a` клиент разбивает имя пакета по точкам и ищет `wildberries` в списке для `com`.

<details>
<summary>Пять изменений из § 2.2 после перехода keqdroid на AGPLv3</summary>

В [§ 2.2](https://gist.github.com/Lemonochka/69ae8afefe17212e4d1994f65bbaef38/45509a5fbeea2f1cb2ed866b58873163e2226b63#22-заимствование-коммитов-опубликованных-уже-под-agpl-30-only) для каждого изменения указан коммит keqdroid. Результаты для обоих APK собраны [по модулям](checks/results.tsv).

**[Загрузка обновлений](https://github.com/Lemonochka/keqdroid/commit/efe4c95ef5f8c93958bc90b86983bb94e0f5a14c).** В версии от 21 ноября (`94a4a4d`) клиент сначала пробовал применить патч. Загрузка по частям была запасным вариантом. Клиент подбирал патч по `fromSha256` и применял его через `FileByFileV1DeltaApplier`. В 1.3.1, 1.3.18 и 1.3.19 файла `zip_piece_download.dart` на прежнем месте нет. Если патч не подходит, 1.3.19 скачивает полный APK. Четыре имени и восемь фрагментов сообщений об ошибках прежнего загрузчика в APK не нашлись.

**[Уведомления](https://github.com/Lemonochka/keqdroid/commit/5516e0da3983fffd57880af1c7d43e4bd85b926c).** В 1.2.52 тест скорости отправлял команды в Android. Снимок от 6 декабря (`9d58879`) уже содержит пустую функцию. В 1.3.19 три вызова остались в `speedtest_page.dart`, но ни один не передаёт команду системе. Вот весь обработчик на строке 79.

```dart
Future<void> _background(String method, [Map<String, Object?>? args]) async {}
```

**[Выбор ядер процессора](https://github.com/Lemonochka/keqdroid/commit/fef648201a6863b4840b59ed99087af66e9bb15f).** В 1.2.52 в `NativeHelper.kt` было объявление `nativeAvoidEfficiencyCores`. В новых APK нет этого имени, `avoidEfficiencyCores`, `cpuinfo_max_freq` и `sched_setaffinity`.

**[Плитка VPN](https://github.com/Lemonochka/keqdroid/commit/4a789806cf77f4cbe35bd22fbede718faa45dd4d).** Через 2,5 секунды оба клиента проверяют, запустился ли сервис. В keqdroid и will 1.2.52 сравнивалось время отправки и приёма команды. В 1.3.19 клиент отмечает неудачу, если сервис остался в состоянии `STOPPED` и с момента запроса прошло хотя бы две секунды. В обоих `classes.dex` сохранилось сообщение `service never got the start after tile tap`.

**[Отправка журнала](https://github.com/Lemonochka/keqdroid/commit/6a92a86ed0457362a8a92f4a7d267f5ff9bb500f).** Надпись «Отправить журнал файлом» осталась. В [keqdroid 0.44.1](https://github.com/Lemonochka/keqdroid/blob/7b859089550b4593df9c64fe750e0ad42d05d89d/lib/services/app_log_service.dart#L97-L137) журналы читаются по очереди. В will с `90b683a` три запроса уходят одновременно. В [тесте копирования](checks/report_test.dart) 1.3.1 брала сведения о завершении процессов с момента открытия экрана, 1.3.19 запрашивала их заново. Копирование и отправка вызывают одну функцию `_all()`. Системное окно отправки тест не открывает.

</details>

<details>
<summary>Как проследить одну строку кода с 5 ноября до всех трёх выпусков</summary>

В обоих APK есть все девять примеров параметров из [§ 6.2](https://gist.github.com/Lemonochka/69ae8afefe17212e4d1994f65bbaef38/45509a5fbeea2f1cb2ed866b58873163e2226b63#62-сохранение-кода-и-текстов-keqdroid-под-обфускацией). Один из них — `mldsa65Verify`. [Генератор keqdroid](https://github.com/Lemonochka/keqdroid/blob/7b859089550b4593df9c64fe750e0ad42d05d89d/lib/utils/config_gen.dart#L2588-L2596) заполняет поле значением `pqv`. В адаптере will для shoes клиент отклоняет конфигурацию, если поле заполнено.

```dart
if ((reality['mldsa65Verify'] ?? '').toString().isNotEmpty) throw ShoesUnsupported('reality mldsa65');
```

Эта проверка есть в `lib/utils/shoes_config.dart` от 5 ноября (`1d7227b`, строка 194) и в 1.2.52 (321). В новой истории она уже есть в `lib/core/shoes_config.dart` в `5f3954f` (358). В выпусках от 19 декабря это строка 393 в Android и macOS, 400 в Windows. В [таблице](checks/history.tsv) у них одна и та же сумма `matching_lines_sha256`, начинающаяся с `df5b20b`. Так можно установить, когда строка уже была в will. Кто её написал первым, одна эта проверка не показывает.

</details>

<details>
<summary>Автозапуск, служебные имена и русские надписи</summary>

В [§ 6.2](https://gist.github.com/Lemonochka/69ae8afefe17212e4d1994f65bbaef38/45509a5fbeea2f1cb2ed866b58873163e2226b63#62-сохранение-кода-и-текстов-keqdroid-под-обфускацией) названы 20 строк, относящихся к автозапуску. Среди них есть и команды вроде `appDetails`. Отдельно я проверил [11 имён классов Android](https://github.com/Lemonochka/keqdroid/blob/7b859089550b4593df9c64fe750e0ad42d05d89d/android/app/src/main/kotlin/com/keqdroid/keqdroid/OemAutostart.kt#L17-L54). В 1.3.1 встречались все 11, в каждом новом APK осталось восемь. С 14 декабря (`39140b6`) приложение запрашивает доступный экран через `resolveActivity` с `MATCH_DEFAULT_ONLY`.

В `classes.dex` остались `QuickConnectActivity`, `native.log`, `/proc/self/fd`, адреса `172.19.0.1` и `172.19.0.2`. Из [примеров миграции и старых компонентов](https://gist.github.com/Lemonochka/69ae8afefe17212e4d1994f65bbaef38/45509a5fbeea2f1cb2ed866b58873163e2226b63#23-оставшиеся-внутренние-имена-и-код-миграции) поиск не нашёл `LegacyNames`, `keqdis_`, `keqtun0`, `libxray.so` и `libmihomo.so` в APK, `keqrnel.exe` и `ApplySystemProxy` в проверенных модулях Windows. [Полный список запросов](checks/results.tsv) включает и совпадения, и пропуски.

В разборе для 1.3.1 указано 230 совпадений из 624 фраз, включая шаблоны. Я взял [четыре редакции перевода](checks/translations.tsv), убрал повторы и шаблоны с `{`, оставил строки с кириллицей длиной от 12 символов. Из 685 фраз нашлись 86 в каждом APK, 92 в Windows и 85 в macOS. Поиск учитывает вхождения в более длинный текст. Списки фраз разные, поэтому разница между 230 и 86 не показывает, сколько надписей изменилось.

В [таблице совпадений](checks/phrases.tsv) есть ключи перевода и длина каждой фразы. Например, `settingsPingKeepAlive` соответствует надписи «Мерить по прогретому соединению».

</details>

### Почему совпадают цвета

При оформлении will я использовал темы keqdroid. У десяти тем из `palettes.dart` от 6 декабря (`51f7d1b`) те же названия, идентификаторы и базовые цвета, что и в [0.33.0](https://github.com/Lemonochka/keqdroid/blob/d73c82c9e557ff9c65cac52edd0f64853ca7f9f3/lib/app/app.dart). Если сравнить их с [0.44.1](https://github.com/Lemonochka/keqdroid/blob/7b859089550b4593df9c64fe750e0ad42d05d89d/lib/app/app.dart#L157-L186), отличается только Sakura.

<p align="center"><img src="assets/palettes.svg" width="720" alt="У Sakura в will и keqdroid 0.33.0 цвет #FF8FB8, в keqdroid 0.44.1 — #E974A4. Остальные девять цветов совпадают."></p>

Три [файла шрифтов](checks/fonts.tsv) тоже совпадают. В Comfortaa, Montserrat и Rubik указана [SIL Open Font License](https://openfontlicense.org/). Шести шейдеров из [§ 2.3](https://gist.github.com/Lemonochka/69ae8afefe17212e4d1994f65bbaef38/45509a5fbeea2f1cb2ed866b58873163e2226b63#23-оставшиеся-внутренние-имена-и-код-миграции) в проверенных пакетах нет.

<a name="licenses"></a>

## Что требуют GPLv3 и AGPLv3

Само по себе сходство интерфейсов не нарушает GPLv3 или AGPLv3. По [§ 0 GPLv3](https://www.gnu.org/licenses/gpl-3.0.html#section0) и [§ 0 AGPLv3](https://www.gnu.org/licenses/agpl-3.0.html#section0) имеет значение, воспроизводит или перерабатывает ли приложение материал, для использования которого нужно разрешение правообладателя. Это касается и кода, и графики. В лицензиях нет порога в процентах совпавших файлов.

**Геобазы.** В [§ 2.3](https://gist.github.com/Lemonochka/69ae8afefe17212e4d1994f65bbaef38/45509a5fbeea2f1cb2ed866b58873163e2226b63#23-оставшиеся-внутренние-имена-и-код-миграции) автор сравнил файлы с правилами маршрутизации по IP-адресам и доменам. В Android и macOS обе базы отличаются от эталона из разбора. Обе базы Windows побайтно совпали с [файлами keqdroid под GPLv3](https://github.com/Lemonochka/keqdroid/blob/8aace2674b30e45c5a86807c6a9eea4dda9010ca/LICENSE). На [странице загрузки](https://dl.steelrat.space/) и внутри пакетов есть [исходные списки, лицензия и скрипт сборки](https://dl.steelrat.space/will-routing-sources-20261218.zip). Из этих списков я заново собрал `geoip.dat` и `geosite.dat` для двух APK, Windows ZIP и macOS. [Все восемь файлов](checks/rebuild.tsv) совпали с теми, которые получает пользователь.

В архиве есть `README.txt` с указанием авторов подборки и датой изменений, а также `COPYING` с текстом GPLv3. Это можно сверить с [§ 4](https://www.gnu.org/licenses/gpl-3.0.html#section4) и [§ 5](https://www.gnu.org/licenses/gpl-3.0.html#section5).

**Ядро.** В [§ 3](https://gist.github.com/Lemonochka/69ae8afefe17212e4d1994f65bbaef38/45509a5fbeea2f1cb2ed866b58873163e2226b63#3-происхождение-прокси-ядра-cfalshoes-036-и-gotatun) автор указал на отсутствие уведомлений для shoes и gotatun. В [дополнении](https://gist.github.com/Lemonochka/69ae8afefe17212e4d1994f65bbaef38/45509a5fbeea2f1cb2ed866b58873163e2226b63#61-исправление-атрибуции-ядра-cfalshoes) он отметил, что в 1.3.1 файл уже появился. У `libshoes.so` в APK 1.3.19 для arm64 [тот же SHA-256](checks/results.tsv), что и в 1.3.1.

В каждом из четырёх пакетов файл `assets/licenses/will-core.txt` содержит имя Alex Lau, [полный текст MIT для shoes](https://github.com/cfal/shoes/blob/9171fb82d89cd9f5c34a7dfd0a3b5dc45157de87/LICENSE), номер версии [gotatun 0.10.2](https://crates.io/crates/gotatun/0.10.2), ссылку на исходники и указание на MPL 2.0.

<details>
<summary>Как проверены уведомления и установщик Windows</summary>

В [§ 2.4](https://gist.github.com/Lemonochka/69ae8afefe17212e4d1994f65bbaef38/45509a5fbeea2f1cb2ed866b58873163e2226b63#24-противоречие-в-лицензии-внутри-самих-сборок) сравниваются `NOTICES.Z` и надпись `All rights reserved.` в `will.exe`. В четырёх распакованных `NOTICES.Z` нет заголовков GPLv3 и AGPLv3, в `will.exe` из ZIP нет этой надписи. Уведомления для ядра и геобаз лежат отдельно. [Проверка](checks/results.tsv) нашла в `will-core.txt` все 1 073 байта текста MIT после нормализации переводов строк и удаления внешних пробелов у эталона.

По [§ 3.2 MPL 2.0](https://www.mozilla.org/en-US/MPL/2.0/#distribution-of-executable-form) пользователю нужны исходники именно распространяемой версии библиотеки. Наличие ссылки на crates.io само по себе не подтверждает, что библиотеку собрали без изменений.

В [установщике Windows](checks/installers.tsv) нашлись точные копии семи из восьми проверенных файлов ZIP, включая оба уведомления и архив исходников. Таким способом подтвердить идентичность самого `will-core.exe` нельзя.

</details>

**Клиент.** Если в новой версии сохранилась переработка keqdroid, условия [§ 5 GPLv3](https://www.gnu.org/licenses/gpl-3.0.html#section5) или [§ 5 AGPLv3](https://www.gnu.org/licenses/agpl-3.0.html#section5) распространяются на произведение целиком. При раздаче через сайт по [§ 6(d) GPLv3](https://www.gnu.org/licenses/gpl-3.0.html#section6) или [§ 6(d) AGPLv3](https://www.gnu.org/licenses/agpl-3.0.html#section6) получателям нужен равноценный доступ к соответствующим исходникам без доплаты. Архив геобаз покрывает только сами базы.

Отдельное требование [§ 13 AGPLv3](https://www.gnu.org/licenses/agpl-3.0.html#section13) касается удалённого взаимодействия с изменённой программой по сети. Сам факт подключения к VPN не устанавливает, что на сервере работает такая программа.

На мой взгляд, разбор не доказывает нарушения лицензий в выпусках от 19 декабря. Общие правила, фразы и отдельные участки логики связывают их с ранними версиями. По этим примерам нельзя установить, что лицензия keqdroid распространяется на весь нынешний клиент. Сравнение целых файлов тоже не доказывает независимую разработку. Выпуск обновления не отменяет обязательств по предыдущим версиям.

<a name="tests"></a>

## Как повторить проверку

[Скачать отчёт со скриптами](https://github.com/ynowo/will/archive/refs/heads/main.zip) · [Дистрибутивы и SHA-256](checks/delivery.tsv) · [Результаты](checks/results.tsv)

<details>
<summary>Проверить один APK или повторить все 819 измерений</summary>

В корне отчёта создайте `downloads` и положите туда хотя бы один APK с исходным именем. [Скрипт](checks/verify.py) сверяет SHA-256 и пропускает отсутствующие файлы.

```bash
python3 -I -S checks/verify.py downloads > local.tsv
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
