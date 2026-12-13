# espl-hudoc

Автор: В'ячеслав Плескач

Скрипт `hudoc.py` і щотижневий індекс метаданих для підбору практики ЄСПЛ з HUDOC (hudoc.echr.coe.int) і HUDOC-EXEC (hudoc.exec.coe.int) у проєкті СДІ. Джерело скрипта скіла `praktyka-espl` плагіна sdi-tools: копію в sdi-tools оновлює `bash skil/onovyty-kopii.sh` (у репозиторії sdi-tools) одразу після push сюди.

Python 3, стандартна бібліотека; `openpyxl` — для `.xlsx`, `pypdf` — для зведеного PDF (`python3 -m pip install -q --break-system-packages openpyxl pypdf`, окремою командою). Запуск — з іншої теки: `python3 -I <шлях>/hudoc.py <команда> …`.

## Індекс

GitHub Actions «Збірка індексу HUDOC» (`.github/workflows/indeks.yml`, щопонеділка й вручну) збирає метадані всієї бази ECHR (≈233 тис. документів, усі мови й види) і HUDOC-EXEC (≈96 тис.) та публікує випуск у Releases: `hudoc.sqlite.gz` (SQLite, таблиці `echr` і `exec`), `meta.json` (дата, кількість, повнота, SHA-256, `max_createddate`), `slovnyky.json` (словники HUDOC). Лишаються три останні випуски. Релізи й `meta.json` публікує лише цей процес.

Скрипт сам завантажує індекс у `~/.cache/hudoc/indeks/` (перевіряє новий випуск не частіше ніж раз на 6 год, звіряє SHA-256) і для вибірок без повнотекстових умов працює з ним, а документи, додані в HUDOC після збирання (`createddate`), добирає запитом до HUDOC. Немає індексу — працює з HUDOC напряму. Індекс старший за 10 днів — попередження.

HUDOC віддає не більше 10 000 записів на запит (`start + length ≤ 10000`): більші вибірки скрипт ділить за датами (`kpdate`, для EXEC — `execpublisheddate`) і зводить без дублів.

## Команди

| Команда | Приклад | Що робить |
|---|---|---|
| `meta` | `meta --derzhava UKR --typ rishennia --porushennia 6-1 --vid 2023-12-13 --vyvid r.xlsx` | вибірка метаданих (індекс + свіжі документи; `--dzherelo api` — лише HUDOC) |
| `poshuk` | `poshuk "constitutional complaint" --derzhava UKR` | те саме + фраза в повному тексті (запит до HUDOC) |
| `lichylnyky` | `lichylnyky --pole respondent --porushennia 8 --tekst "search warrant"` | лічильники за полем (refiners) |
| `texts` | `texts --z-file r.tsv` | тексти в кеш, розбиття на розділи й пункти |
| `grep` | `grep "search warrant" --z-file r.tsv --rozdil "LAW\|ASSESS"` | регулярний вираз у текстах, з розділом і пунктом (`--dumky` — і в окремих думках) |
| `punkt` | `punkt 001-115871 103-104 --pereklad` | дослівні пункти; з `--pereklad` — пункти українського перекладу; `--dumka` — пункти окремих думок |
| `predmet` | `predmet --z-file r.tsv --vyvid p.tsv` | пакетом: предмет справи, ключові слова шапки, висновки, підстави неприйнятності ухвал (з підсумкових речень) |
| `struktura` | `struktura 001-233206` | розділи, кількість пунктів, пропущені номери, окремі думки |
| `report` | `report --z-file r.tsv --xlsx r.xlsx --pdf r.pdf` | реєстр Excel і зведений PDF (PDF з HUDOC) із закладками |
| `pereklad` | `pereklad 21722/11` | українські переклади: повний / резюме, перекладач, статус, українська назва з тексту перекладу (`--bez-nazv` — без неї) |
| `vykonannia` | `vykonannia 21722/11` | стан виконання з картки справи HUDOC-EXEC і останні документи КМ |
| `slovnyky` | `slovnyky --tezaurus impartial` | словники HUDOC |
| `pozytsii` | `pozytsii давност --povno` | картки позицій (див. нижче) |
| `indeks` | `indeks --stan` / `--onovyty` / `--zibraty ТЕКА` | стан і оновлення індексу; збирання (для Actions) |

Фільтри `meta`/`poshuk`/`lichylnyky`: `--derzhava`, `--typ` (rishennia, ukhvaly, komunikovani, rezume, rezoliutsii, konsultatyvni, pereklady, vsi), `--mova`, `--sklad` (vp, palata, komitet), `--vazhlyvist` (key, 1, 2, 3), `--stattia`, `--porushennia`, `--neporushennia`, `--zaiava`, `--ecli`, `--vid`/`--do`, `--okrema-dumka`, `--tezaurus`, `--tekst`, `--zapyt`, `--limit`, `--kolonky`, `--vyvid`, `--dzherelo`.

## Картки позицій

`pozytsii/pozytsii.csv` — тематичні картки «загальних принципів» (етап 5 плану): `id, tema, pidtema, stattia, teza` (власне формулювання), `sprava_ukr` (з тексту перекладу), `sprava_en, zaiava, data, sklad, vazhlyvist, itemid, punkty, tsytata_en` (дослівно з HUDOC), `pereklad_itemid, pereklad_status, tsytata_ukr` (дослівно з перекладу, якщо HUDOC його віддає), `status_kartky, dodano, url`. Скрипт читає файл із клону або завантажує його з GitHub (кеш на добу): `pozytsii давност`, `pozytsii --tema "Справи суддів" --povno`, `pozytsii --stattia 10 --vyvid k.xlsx`. Картки зі статусом «зразок — на погодження» ще не затверджені власником.

## Розбиття текстів

Пункт Суду — абзац «N. …», що продовжує нумерацію; основний текст починається після формули «Delivers the following judgment» / «decides as follows» / «постановляє таке рішення» (до неї — шапка і зміст великих рішень). Короткий нумерований рядок без кінцевого знака, що не закінчується службовим словом, — підзаголовок, а не пункт; нумерація цитованих законів не плутається з пунктами Суду. Окремі думки — окрема частина з власною нумерацією. Заголовки впізнаються за текстом без урахування регістру (англ. і укр.). Таблиці додатків — рядками «комірка | комірка». Перевірено 13.12.2026 на 22 документах 1985–2026 років (16 англ., 6 укр. перекладів): усі розібрано правильно.

## Що врахувати

- Пошук HUDOC за полями неточний — скрипт додатково фільтрує на своєму боці.
- Коди `importance` у HUDOC зсунуті (1 = Key cases, 2 = рівень 1 …); скрипт приймає людські значення.
- Нумерація пунктів оригіналу й українського перекладу збігається; пропуски в перекладі показує `struktura`.
- Український документ класифікується: переклад Мін'юсту / Офісу Уповноваженого, інший переклад, резюме.
- Стан виконання — з картки справи (CEC), а не з документів засідань.
- Для частини старих документів HUDOC не віддає текст — скрипт попереджає.
- Ввічливість: власний User-Agent, не більше 2 запитів на секунду, повтор на 429/5xx, кеш `~/.cache/hudoc` (змінна `HUDOC_CACHE`).
