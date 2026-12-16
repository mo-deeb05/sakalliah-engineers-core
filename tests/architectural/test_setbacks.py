"""اختبار حساب مساحة البناء بعد الارتدادات، ومقارنته بـshapely لو موجودة."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from core.utilities.units import setbacks_area  # noqa: E402


def main():
    r = setbacks_area(20.0, 12.0, 3.0, 2.0, 2.0, 2.0)
    ok = abs(r["buildable_area_m2"] - 120.0) < 1e-9
    print(("  PASS" if ok else "  FAIL"), "مساحة البناء = 120 م2 (20-5) × (12-4)")
    try:
        from shapely.geometry import box
    except Exception:
        print("  SKIP مقارنة shapely: المكتبة مش مثبتة")
        return 0 if ok else 1
    poly = box(3.0, 2.0, 20.0 - 2.0, 12.0 - 2.0)  # front, right → length-back, width-left
    ok2 = abs(poly.area - r["buildable_area_m2"]) < 1e-9
    print(("  PASS" if ok2 else "  FAIL"), "shapely: نفس المساحة 120 م2")
    try:
        setbacks_area(20.0, 12.0, 12.0, 10.0, 0.0, 0.0)
        print("  FAIL ارتداد بيقفل الأرض لازم يرفع خطأ")
        return 1
    except ValueError:
        print("  PASS ارتداد بيقفل الأرض بيرفع خطأ")
    return 0 if (ok and ok2) else 1


if __name__ == "__main__":
    sys.exit(main())
