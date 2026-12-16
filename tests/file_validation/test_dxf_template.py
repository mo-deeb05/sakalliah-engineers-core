"""فحص ملف DXF: يتولد من بيانات المشروع، يتقرأ تاني، ويتدقق."""
import json
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "templates", "drawings"))


def main():
    try:
        import ezdxf  # noqa: F401
    except Exception:
        print("  SKIP ezdxf مش مثبتة — الاختبار ما اتنفذش")
        return 0
    import dxf_template
    proj = json.load(open(os.path.join(ROOT, "projects", "calibration_project", "project.json"), encoding="utf-8"))
    with tempfile.TemporaryDirectory() as td:
        out = os.path.join(td, "cal.dxf")
        res = dxf_template.build(proj, out)
    checks = [
        ("audit صفر أخطاء", res["audit_errors"] == 0),
        ("فيه عناصر", res["entities"] > 0),
        ("الوحدات متر (6)", res["units"] == 6),
        ("طبقات AXIS/FRAME/TEXT موجودة", {"AXIS", "FRAME", "TEXT"}.issubset(set(res["layers"]))),
    ]
    ok = all(c[1] for c in checks)
    for name, passed in checks:
        print(("  PASS" if passed else "  FAIL"), name)
    print("  تفاصيل:", {k: res[k] for k in ("entities", "units", "audit_errors")})
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
