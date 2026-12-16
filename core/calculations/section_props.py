"""خصائص مقطع مستطيل — حسابات مغلقة بدون مكتبات.

A  = b*h
Ix = b*h^3/12   (حول المحور الأفقي)
Iy = h*b^3/12
Zx = b*h^2/6    (معامل المقطع المرن)
الوحدات: المدخلات بالمليمتر، والنتائج mm2 و mm4 و mm3.
"""


def rectangle(b_mm: float, h_mm: float) -> dict:
    if b_mm <= 0 or h_mm <= 0:
        raise ValueError("أبعاد المقطع لازم تكون أكبر من صفر")
    return {
        "inputs": {"b_mm": b_mm, "h_mm": h_mm},
        "A_mm2": b_mm * h_mm,
        "Ix_mm4": b_mm * h_mm ** 3 / 12.0,
        "Iy_mm4": h_mm * b_mm ** 3 / 12.0,
        "Zx_mm3": b_mm * h_mm ** 2 / 6.0,
        "formula": "A=b*h ; Ix=b*h^3/12 ; Iy=h*b^3/12 ; Zx=b*h^2/6",
    }
