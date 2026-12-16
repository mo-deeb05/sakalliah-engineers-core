"""تحويلات وحدات صريحة، بدون مكتبات. الهدف منع أخطاء الوحدات في الكود."""

MM_PER_M = 1000.0
N_PER_KN = 1000.0


def m_to_mm(x: float) -> float:
    return x * MM_PER_M


def mm_to_m(x: float) -> float:
    return x / MM_PER_M


def knm_to_nmm(x: float) -> float:
    """kN.m إلى N.mm"""
    return x * 1_000_000.0


def kn_m_to_n_mm(x: float) -> float:
    """kN/m إلى N/mm (نفس القيمة الرقمية)."""
    return x


def mpa_to_kpa(x: float) -> float:
    return x * 1000.0


def area_m2(length_m: float, width_m: float) -> float:
    if length_m <= 0 or width_m <= 0:
        raise ValueError("الأبعاد لازم تكون أكبر من صفر")
    return length_m * width_m


def setbacks_area(length_m: float, width_m: float, front: float, back: float,
                  right: float, left: float) -> dict:
    """مساحة البناء المسموحة بعد الارتدادات، مع رفض أي ارتداد بيقفل الأرض."""
    net_l = length_m - front - back
    net_w = width_m - right - left
    if net_l <= 0 or net_w <= 0:
        raise ValueError("الارتدادات أكبر من الأرض نفسها")
    return {
        "net_length_m": net_l,
        "net_width_m": net_w,
        "buildable_area_m2": net_l * net_w,
        "plot_area_m2": length_m * width_m,
        "formula": "(L - front - back) * (W - right - left)",
    }
