#!/usr/bin/env bash
# Офлайн-тести hudoc.py цього репозиторію тими самими перевірками, що й копії в sdi-tools.
# Автор: В'ячеслав Плескач. З 20.12.2026 (аудит практики, «Можливості покращення» етапу 3, реєстр пропозицій № 215).
#
# Тести hudoc.py ведуться в одному місці — sdi-tools: tests/test_praktyka.py (класи Hudoc, HudocRozbir, Daty, AudytEtap5Hudoc, AudytRaund3Hudoc,
# AudytRaund1, AudytEtap3) і audyt_kontrol_praktyky.py (перевірки 17, 18, 15, 16, 17б, 18б, 18в, 20, 21а–21г, 36а, 36б).
# Скрипт копіює sdi-tools у тимчасову теку, підставляє hudoc.py з цього репозиторію замість копії скіла і запускає
# ці тести та контроль симптомів лише для hudoc. Мережу закрито (недійсний проксі): HUDOC у тестах підмінено, тож
# звернення до мережі — помилка тесту, а не тихий запит.
#
# Запуск:  bash tests/testy.sh <тека клону sdi-tools> [<шлях до hudoc.py>]
# Код: 0 — усе пройшло; 1 — є падіння; 2 — неправильний виклик.
set -euo pipefail
SDI="${1:-}"; HUDOC="${2:-$(cd "$(dirname "$0")/.." && pwd)/hudoc.py}"
if [ -z "$SDI" ] || [ ! -f "$SDI/tests/test_praktyka.py" ] || [ ! -f "$SDI/audyt_kontrol_praktyky.py" ]; then
  echo "Потрібна тека клону sdi-tools (з tests/test_praktyka.py і audyt_kontrol_praktyky.py)" >&2; exit 2
fi
[ -f "$HUDOC" ] || { echo "Немає $HUDOC" >&2; exit 2; }
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
cp -a "$SDI/." "$T/sdi"
cp "$HUDOC" "$T/sdi/skills/praktyka-espl/scripts/hudoc.py"
echo "hudoc.py: $(grep -m1 '^VERSIA' "$HUDOC"); sdi-tools: $(git -C "$SDI" log -1 --format='%h %cs' 2>/dev/null || echo 'не git')"
export HTTPS_PROXY=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 https_proxy=http://127.0.0.1:9 http_proxy=http://127.0.0.1:9 NO_PROXY= no_proxy=
export HUDOC_CACHE="$T/kesh" PYTHONDONTWRITEBYTECODE=1
cd "$T"
KOD=0
python3 -I -m unittest discover -s sdi/tests -p 'test_praktyka*.py' -v \
  -k Hudoc -k HudocRozbir -k Daty -k AudytRaund1.test_17 -k AudytRaund1.test_18 -k AudytEtap3 -k AudytEtap5Hudoc -k AudytRaund3Hudoc || KOD=1
# Контроль симптомів: ті самі функції, що й на пакеті аудиту, лише для hudoc.
python3 -I - "$T/sdi" <<'PY' || KOD=1
import importlib.util, pathlib, sys
korin = pathlib.Path(sys.argv[1])
sys.path.insert(0, str(korin))
spec = importlib.util.spec_from_file_location("kontrol", korin / "audyt_kontrol_praktyky.py")
k = importlib.util.module_from_spec(spec); spec.loader.exec_module(k)
m, pr = k.zavantazhyty("hudoc", korin / "skills/praktyka-espl/scripts/hudoc.py")
if m is None:
    sys.exit(f"hudoc.py не завантажився: {pr}")
symptomy = 0
for n, mod, opys, f in k.PEREVIRKY:
    if mod != "hudoc":
        continue
    try:
        s, v = f(m)
    except Exception as e:  # noqa: BLE001
        s, v = True, f"помилка виклику: {type(e).__name__}: {e}"
    symptomy += bool(s)
    print(f"{'СИМПТОМ' if s else 'ok     '}  № {n}: {opys}" + (f" — {k.skorotyty(v, 200)}" if s else ""))
print(f"Контроль симптомів hudoc: {symptomy} із {sum(1 for x in k.PEREVIRKY if x[1] == 'hudoc')}")
sys.exit(1 if symptomy else 0)
PY
[ "$KOD" = 0 ] && echo "УСІ ТЕСТИ hudoc.py ПРОЙШЛИ" || echo "Є ПАДІННЯ — див. вище"
exit "$KOD"
