"""اختبار خصائص مقطع 300×600 مقابل الحساب المغلق."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from core.calculations.section_props import rectangle  # noqa: E402


def main():
    r = rectangle(300.0, 600.0)
    checks = [
        ("A = 180000 mm2", abs(r["A_mm2"] - 180000.0) < 1e-6),
        ("Ix = 5.4e9 mm4", abs(r["Ix_mm4"] - 5.4e9) < 1e3),
        ("Iy = 1.35e9 mm4", abs(r["Iy_mm4"] - 1.35e9) < 1e3),
        ("Zx = 1.8e7 mm3", abs(r["Zx_mm3"] - 1.8e7) < 1e-3),
    ]
    ok = all(c[1] for c in checks)
    for name, passed in checks:
        print(("  PASS" if passed else "  FAIL"), name)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
