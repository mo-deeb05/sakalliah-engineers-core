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
        results.append((rel, p.returncode))
    print("\n=== الملخص")
    failed = 0
    for rel, code in results:
        print(("PASS" if code == 0 else "FAIL"), rel)
        if code != 0:
            failed += 1
    print(f"\n{len(results) - failed}/{len(results)} نجحوا")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
