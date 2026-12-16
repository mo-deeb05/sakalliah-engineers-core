#!/usr/bin/env python3
"""قالب DXF: إطار لوحة + شبكة محاور + طبقات منظمة، من project.json.

الاستخدام: python3 dxf_template.py <project.json> <out.dxf>
بيرجع exit 0 لو الملف اتولد واتقرأ تاني بـaudit صفر أخطاء.
"""
import json
import sys


def build(project: dict, out_path: str) -> dict:
    import ezdxf
    from ezdxf import units

    doc = ezdxf.new("R2010", setup=True)
    doc.units = units.M
    for name, color in (("AXIS", 1), ("COLUMNS", 3), ("SLAB", 5), ("FRAME", 7), ("TEXT", 2)):
        if name not in doc.layers:
            doc.layers.add(name, color=color)

    msp = doc.modelspace()
    plot = project.get("site", {}).get("plot", {})
    length = plot.get("length_m")
    width = plot.get("width_m")
    if not length or not width:
        raise ValueError("بيانات الأرض ناقصة: مفيش أبعاد معتمدة في project.json")

    # إطار اللوحة
    msp.add_lwpolyline([(0, 0), (length, 0), (length, width), (0, width)], close=True,
                       dxfattribs={"layer": "FRAME"})
    # شبكة محاور كل 4 متر
    x = 0.0
    idx = 1
    while x <= length:
        msp.add_line((x, 0), (x, width), dxfattribs={"layer": "AXIS", "linetype": "DASHED"})
        msp.add_text(f"{idx}", dxfattribs={"layer": "TEXT", "height": 0.4}).set_placement((x, width + 0.6))
        x += 4.0
        idx += 1
    y = 0.0
    idx = 1
    while y <= width:
        msp.add_line((0, y), (length, y), dxfattribs={"layer": "AXIS", "linetype": "DASHED"})
        msp.add_text(chr(64 + idx), dxfattribs={"layer": "TEXT", "height": 0.4}).set_placement((-0.9, y))
        y += 4.0
        idx += 1

    doc.saveas(out_path)

    check = ezdxf.readfile(out_path)
    audit = check.audit()
    return {
        "path": out_path,
        "entities": len(list(check.modelspace())),
        "layers": sorted(l.dxf.name for l in check.layers),
        "units": check.units,
        "audit_errors": len(audit.errors),
        "audit_fixes": len(audit.fixes),
    }


def main(argv):
    if len(argv) != 3:
        print("الاستخدام: dxf_template.py <project.json> <out.dxf>")
        return 2
    with open(argv[1], encoding="utf-8") as f:
        project = json.load(f)
    res = build(project, argv[2])
    ok = res["audit_errors"] == 0 and res["entities"] > 0
    print(("PASS" if ok else "FAIL"), json.dumps(res, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
