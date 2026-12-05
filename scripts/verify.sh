#!/usr/bin/env bash
# Run the five Daddy Panth Lab verify suites. Build first if the lab HTML is missing.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
if [[ ! -f releases/daddy-panth-lab.html ]]; then
  echo "No built lab found; running src/build.py first..."
  python3 src/build.py
fi
echo "=== verify.py (v2 engine vs hand-calcs) ==="
python3 verify/verify.py
echo "=== verify_charts.py (overview charts vs engine) ==="
python3 verify/verify_charts.py
echo "=== verify_v3.py (live target, kill line, Coach, filters) ==="
python3 verify/v3/verify_v3.py
echo "=== link_test.py (DaddyPanthLink.ps1 vs mock League client) ==="
python3 verify/v3/link_test.py
echo "=== e2e_test.py (lab HTML + Link + mock client in Chrome) ==="
python3 verify/v3/e2e_test.py
echo "All suites finished."
