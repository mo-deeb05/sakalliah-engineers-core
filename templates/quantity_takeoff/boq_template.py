#!/usr/bin/env python3
"""قالب حصر بمعادلات حقيقية: خلايا مدخلات + معادلات + ملخص.

الاستخدام: python3 boq_template.py <out.xlsx> [length_m width_m thickness_m]
مفيش أرقام ثابتة في الملخص: كله معادلات، فتغيير أي مدخل بيغير الإجمالي.
"""
import sys


def build(out_path: str, length: float = 0.0, width: float = 0.0, thickness: float = 0.0) -> dict:
    from openpyxl import Workbook

    wb = Workbook()
    ws = wb.active
    ws.title = "BOQ"
    headers = ["البند", "الطول (م)", "العرض (م)", "السُمك (م)", "العدد", "الكمية", "الوحدة"]
    ws.append(headers)
    rows = [
        ("بلاطة", length, width, thickness, 1),
        ("كمرات", 0, 0, 0, 1),
        ("أعمدة", 0, 0, 0, 1),
    ]
    for i, (name, l, w, t, n) in enumerate(rows, start=2):
        ws.cell(row=i, column=1, value=name)
        ws.cell(row=i, column=2, value=l)
        ws.cell(row=i, column=3, value=w)
        ws.cell(row=i, column=4, value=t)
        ws.cell(row=i, column=5, value=n)
        ws.cell(row=i, column=6, value=f"=B{i}*C{i}*D{i}*E{i}")
        ws.cell(row=i, column=7, value="م3")
    last = 1 + len(rows)
    ws.cell(row=last + 2, column=1, value="إجمالي الخرسانة")
    ws.cell(row=last + 2, column=6, value=f"=SUM(F2:F{last})")
    ws.cell(row=last + 2, column=7, value="م3")
    wb.save(out_path)
    return {"path": out_path, "rows": len(rows), "total_cell": f"F{last + 2}"}


def main(argv):
    if len(argv) < 2:
        print("الاستخدام: boq_template.py <out.xlsx> [length width thickness]")
        return 2
    args = [float(a) for a in argv[2:5]]
    while len(args) < 3:
        args.append(0.0)
    res = build(argv[1], *args)
    print("PASS", res)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
