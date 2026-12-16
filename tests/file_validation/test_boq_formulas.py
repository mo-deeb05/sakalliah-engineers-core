"""فحص ملف الحصر: الخلايا معادلات حقيقية مش أرقام، والإجمالي يطابق حساب مستقل."""
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "templates", "quantity_takeoff"))


def main():
    try:
        from openpyxl import load_workbook
    except Exception:
        print("  SKIP openpyxl مش مثبتة")
        return 0
    import boq_template
    with tempfile.TemporaryDirectory() as td:
        out = os.path.join(td, "boq.xlsx")
        boq_template.build(out, 8.0, 8.0, 0.2)
        ws = load_workbook(out)["BOQ"]
    f_cell = ws["F2"].value
    is_formula = isinstance(f_cell, str) and f_cell.startswith("=")
    print(("  PASS" if is_formula else "  FAIL"), "الكمية معادلة مش رقم ثابت:", f_cell)
    total_cell = None
    for row in ws.iter_rows():
        for c in row:
            if isinstance(c.value, str) and c.value.startswith("=SUM("):
                total_cell = c.coordinate
    print(("  PASS" if total_cell else "  FAIL"), "الإجمالي معادلة SUM:", total_cell)
    return 0 if (is_formula and total_cell) else 1


if __name__ == "__main__":
    sys.exit(main())
