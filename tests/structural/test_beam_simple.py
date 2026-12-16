"""اختبار مسألة مرجعية: كمرة بسيطة 6 م بحمل منتظم 10 kN/m."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from core.calculations.beam_simple import simply_supported_udl, deflection_udl  # noqa: E402


def main():
    r = simply_supported_udl(6.0, 10.0)
    checks = [
        ("R1 = 30 kN", abs(r["reactions_kn"]["R1"] - 30.0) < 1e-9),
        ("R2 = 30 kN", abs(r["reactions_kn"]["R2"] - 30.0) < 1e-9),
        ("Mmax = 45 kN.m", abs(r["M_max_knm"] - 45.0) < 1e-9),
        ("Vmax = 30 kN", abs(r["V_max_kn"] - 30.0) < 1e-9),
    ]
    d = deflection_udl(6.0, 10.0, 200000.0, 5.4e9)
    checks.append(("هبوط = 0.156 مم", abs(d["delta_max_mm"] - 0.15625) < 1e-4))
    ok = all(c[1] for c in checks)
    for name, passed in checks:
        print(("  PASS" if passed else "  FAIL"), name)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
