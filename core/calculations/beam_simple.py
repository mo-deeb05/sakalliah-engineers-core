"""كمرة بسيطة الارتكاز بحمل منتظم — حسابات مغلقة (closed form) بدون أي مكتبة.

المعادلات المستخدمة (كمرة طولها L، حمل منتظم w):
    R1 = R2 = w*L/2
    Mmax = w*L^2/8   عند منتصف البحر
    Vmax = w*L/2     عند الارتكاز

الوحدات: L بالمتر، w بالـ kN/m، الناتج kN و kN.m.
كل دالة بترجع dict فيه المدخلات والنتائج، عشان أي رقم يبقى قابل للتتبع.
"""


def simply_supported_udl(length_m: float, w_kn_m: float) -> dict:
    if length_m <= 0:
        raise ValueError("الطول لازم يكون أكبر من صفر")
    reactions = w_kn_m * length_m / 2.0
    m_max = w_kn_m * length_m ** 2 / 8.0
    v_max = reactions
    return {
        "inputs": {"length_m": length_m, "w_kn_m": w_kn_m},
        "reactions_kn": {"R1": reactions, "R2": reactions},
        "M_max_knm": m_max,
        "V_max_kn": v_max,
        "formula": "R=wL/2 ; Mmax=wL^2/8 ; Vmax=wL/2",
    }


def deflection_udl(length_m: float, w_kn_m: float, e_mpa: float, i_mm4: float) -> dict:
    """أقصى هبوط: 5wL^4/(384EI) — بتحويل الوحدات بوضوح.

    w بالـ kN/m، E بالـ MPa (=N/mm2)، I بالـ mm4. الناتج بالمليمتر.
    """
    if e_mpa <= 0 or i_mm4 <= 0:
        raise ValueError("E و I لازم يكونوا أكبر من صفر")
    w_n_mm = w_kn_m  # kN/m = N/mm
    l_mm = length_m * 1000.0
    delta_mm = 5.0 * w_n_mm * l_mm ** 4 / (384.0 * e_mpa * i_mm4)
    return {
        "inputs": {"length_m": length_m, "w_kn_m": w_kn_m, "E_MPa": e_mpa, "I_mm4": i_mm4},
        "delta_max_mm": delta_mm,
        "formula": "delta = 5wL^4/(384EI) مع L بالمليمتر و w = N/mm",
    }
