#!/usr/bin/env python3
"""مشغّل الاختبارات: بيدور على tests/**/test_*.py وينفذها ويرجع exit 0 لو كله نجح."""
import glob
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    files = sorted(glob.glob(os.path.join(ROOT, "tests", "**", "test_*.py"), recursive=True))
    if not files:
        print("مفيش اختبارات")
        return 2
    results = []
    for f in files:
        rel = os.path.relpath(f, ROOT)
        print(f"\n=== {rel}")
        p = subprocess.run([sys.executable, f], capture_output=True, text=True)
        if (p.stdout or "").strip():
            print(p.stdout.strip())
        if p.stderr.strip():
            print("STDERR:", p.stderr.strip()[:800])
        skips = [l for l in (p.stdout or "").splitlines() if l.strip().startswith("SKIP")]
        results.append((rel, p.returncode, len(skips)))
    print("\n=== الملخص")
    failed = 0
    partial = 0
    passed = 0
    for rel, code, nskip in results:
        tag = "PASS" if code == 0 and nskip == 0 else ("PARTIAL" if code == 0 else "FAIL")
        print(tag, rel, (f"— فيه {nskip} جزء SKIP (غير مُتحقق)" if nskip else ""))
        if code != 0:
            failed += 1
        elif nskip:
            partial += 1
        else:
            passed += 1
    print(f"\n{passed} PASS + {partial} PARTIAL + {failed} FAIL (إجمالي {len(results)} اختبار)")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
