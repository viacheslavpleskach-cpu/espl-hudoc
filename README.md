# espl-hudoc

Автор: В'ячеслав Плескач

Скрипт `hudoc.py` для швидкого підбору практики ЄСПЛ з HUDOC (hudoc.echr.coe.int) і HUDOC-EXEC (hudoc.exec.coe.int) у проєкті СДІ. Джерело скрипта скіла `praktyka-espl`; копія скрипта потрапляє в плагін sdi-tools через `bash skil/onovyty-kopii.sh`.

Лише стандартна бібліотека Python 3 (для `.xlsx` — `openpyxl`, якщо встановлено; інакше TSV). Запуск — з іншої теки: `python3 -I <шлях>/hudoc.py <команда> …`.

## Команди

| Команда | Приклад | Що робить |
|---|---|---|
| `meta` | `meta --derzhava UKR --typ rishennia --porushennia 6-1 --vid 2023-12-13 --vyvid r.xlsx` | вибірка метаданих за фільтрами |
| `poshuk` | `poshuk "constitutional complaint" --derzhava UKR` | те саме + фраза в повному тексті (кілька фраз — через AND) |
| `lichylnyky` | `lichylnyky --pole respondent --porushennia 8 --tekst "search warrant"` | лічильники за полем (refiners) |
| `texts` | `texts --z-file r.tsv` | завантажити тексти в кеш і розбити на розділи й пункти |
| `grep` | `grep "search warrant" --z-file r.tsv --rozdil "LAW\|ASSESS"` | регулярний вираз у текстах вибірки, з розділом і пунктом |
| `punkt` | `punkt 001-115871 103-104 --pereklad` | дослівні пункти; з `--pereklad` — поряд пункти українського перекладу |
| `pereklad` | `pereklad 21722/11` | українські переклади справи: повний / резюме, перекладач, статус |
| `vykonannia` | `vykonannia 21722/11` | стан виконання з картки справи HUDOC-EXEC і останні документи КМ |
| `slovnyky` | `slovnyky --tezaurus "impartial"` | словники HUDOC (тезаурус, органи, типи) |

Фільтри `meta`/`poshuk`/`lichylnyky`: `--derzhava`, `--typ` (rishennia, ukhvaly, komunikovani, rezume, rezoliutsii, konsultatyvni, pereklady, vsi), `--mova`, `--sklad` (vp, palata, komitet), `--vazhlyvist` (key, 1, 2, 3), `--stattia`, `--porushennia`, `--neporushennia`, `--zaiava`, `--ecli`, `--vid`/`--do`, `--okrema-dumka`, `--tezaurus`, `--tekst`, `--zapyt` (сирий фрагмент запиту HUDOC), `--limit`, `--kolonky`, `--vyvid`.

## Що врахувати

- Пошук HUDOC за полями неточний — скрипт додатково фільтрує державу, порушення й номер заяви на своєму боці.
- Коди `importance` у HUDOC зсунуті (1 = Key cases, 2 = рівень 1 …); скрипт приймає людські значення.
- Нумерація пунктів оригіналу й українського перекладу збігається — на цьому побудовано `punkt --pereklad`.
- Український документ класифікується: переклад Мін'юсту / Офісу Уповноваженого, неофіційний переклад, резюме (резюме не цитувати як текст рішення).
- Стан виконання — з картки справи (CEC), а не з документів засідань.
- Для частини старих документів HUDOC не віддає текст — скрипт попереджає.
- Ввічливість: власний User-Agent, не більше 2 запитів на секунду, повтор на 429/5xx, кеш `~/.cache/hudoc` (змінна `HUDOC_CACHE`).

## Далі (план напряму 2)

Етап 3 — точніше розбиття на розділи (цитати законів, заголовки), `report`; етап 4 — GitHub Actions «Збірка індексу HUDOC» з релізами (`hudoc_meta.parquet`, `hudoc_exec.parquet`, `pereklady_ukr.parquet`, `slovnyky.json`, `meta.json`); етап 5 — картки позицій `pozytsii/`.
