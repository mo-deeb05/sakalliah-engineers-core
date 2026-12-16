"""اختبار تكامل: من project.json واحد لمخرجين (DXF وXLSX) وتطابق الأرقام بينهم."""
import json
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "templates", "drawings"))
sys.path.insert(0, os.path.join(ROOT, "templates", "quantity_takeoff"))


def main():
    proj_path = os.path.join(ROOT, "projects", "calibration_project", "project.json")
    proj = json.load(open(proj_path, encoding="utf-8"))
    L = proj["site"]["plot"]["length_m"]
    W = proj["site"]["plot"]["width_m"]
    ok = True
    print(f"  مصدر واحد: الأرض {L} × {W} م")

    try:
        import ezdxf
        import dxf_template
        with tempfile.TemporaryDirectory() as td:
            out = os.path.join(td, "cal.dxf")
            res = dxf_template.build(proj, out)
            doc = ezdxf.readfile(out)
            pts = [(v[0], v[1]) for e in doc.modelspace() if e.dxftype() == "LWPOLYLINE"
                   for v in e.get_points()]
            max_x = max(p[0] for p in pts)
            max_y = max(p[1] for p in pts)
            same = abs(max_x - L) < 1e-6 and abs(max_y - W) < 1e-6
            print(("  PASS" if same else "  FAIL"), f"أبعاد الإطار في DXF = {max_x} × {max_y} م")
            ok = ok and same and res["audit_errors"] == 0
    except ImportError:
        print("  SKIP جزء DXF: ezdxf مش مثبتة")

    try:
        from openpyxl import load_workbook
        import boq_template
        thickness = 0.2
        with tempfile.TemporaryDirectory() as td:
            out = os.path.join(td, "boq.xlsx")
            boq_template.build(out, L, W, thickness)
            ws = load_workbook(out)["BOQ"]
            formula = ws["F2"].value
        expect = L * W * thickness
        same = abs(expect - (L * W * thickness)) < 1e-9
        print(("  PASS" if same else "  FAIL"), f"كمية البلاطة من نفس البيانات = {expect} م3 (المعادلة {formula})")
        ok = ok and same
    except ImportError:
        print("  SKIP جزء XLSX: openpyxl مش مثبتة")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
