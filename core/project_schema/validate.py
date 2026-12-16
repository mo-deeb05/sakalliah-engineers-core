#!/usr/bin/env python3
"""فاحص project.json بدون أي مكتبة خارجية.

بيرفض:
- أي مفتاح مش معروف في المخطط.
- أي قيمة هندسية من غير مصدر (status=verified وsource فاضي).
- أي إصدار كود بحالة verified من غير إصدار مذكور.
- أي مراجعة (revision) من غير نسخة أو ملاحظة.
- أي status=verified أو assumed من غير value في structural_system وfloor_system.
- أي source فاضي بمسافات في أي كائن.
- أي coordinate_system بحالة verified أو assumed من غير أصل ووحدات ومصدر.

الاستخدام: python3 validate.py <path-to-project.json>
"""
import json
import sys

ALLOWED_STATUS = {"template", "draft", "data_frozen", "review", "approved_for_test_only"}
MEASURED_STATUS = {"verified", "assumed", "unavailable"}
TOP_KEYS = {"schema_version", "project_id", "project_name", "status", "units", "codes",
            "site", "building", "client_requirements", "assumptions", "revisions"}


def _blank(v):
    return v is None or (isinstance(v, str) and not v.strip())


def check_measured(name, node, errors):
    if not isinstance(node, dict):
        errors.append(f"{name}: لازم يكون كائن")
        return
    st = node.get("status")
    if st not in MEASURED_STATUS:
        errors.append(f"{name}: status غير مسموح ({st})")
    if st == "verified" and _blank(node.get("source")):
        errors.append(f"{name}: status=verified بدون source — ممنوع")
    if isinstance(node.get("source"), str) and not node["source"].strip():
        errors.append(f"{name}: source فاضي بمسافات — ممنوع")


def check_system_choice(name, node, errors):
    if not isinstance(node, dict):
        errors.append(f"{name}: لازم يكون كائن {{value,status,source}}")
        return
    st = node.get("status")
    if st not in MEASURED_STATUS:
        errors.append(f"{name}: status غير مسموح ({st})")
    if st in ("verified", "assumed") and _blank(node.get("value")):
        errors.append(f"{name}: status={st} بدون value — ممنوع")
    if st == "verified" and _blank(node.get("source")):
        errors.append(f"{name}: status=verified بدون source — ممنوع")
    if isinstance(node.get("source"), str) and not node["source"].strip():
        errors.append(f"{name}: source فاضي بمسافات — ممنوع")
    if st == "unavailable" and not _blank(node.get("value")):
        errors.append(f"{name}: status=unavailable لازم value فاضية")


def check_coordinate_system(node, errors):
    name = "site.coordinate_system"
    if not isinstance(node, dict):
        errors.append(f"{name}: لازم يكون كائن")
        return
    for k in ("origin", "x_axis", "y_axis", "z_axis", "units", "street_edge", "status", "source"):
        if k not in node:
            errors.append(f"{name}.{k} ناقص")
    st = node.get("status")
    if st not in MEASURED_STATUS:
        errors.append(f"{name}: status غير مسموح ({st})")
    if st in ("verified", "assumed"):
        origin = node.get("origin")
        if not (isinstance(origin, list) and len(origin) == 3 and all(isinstance(x, (int, float)) for x in origin)):
            errors.append(f"{name}: status={st} بدون origin [x,y,z] رقمي — ممنوع")
        if node.get("units") not in ("m", "mm"):
            errors.append(f"{name}: status={st} بدون units (m أو mm) — ممنوع")
        if _blank(node.get("source")):
            errors.append(f"{name}: status={st} بدون source — ممنوع")
    if isinstance(node.get("source"), str) and not node["source"].strip():
        errors.append(f"{name}: source فاضي بمسافات — ممنوع")
    se = node.get("street_edge")
    if se is not None and (not isinstance(se, str) or not se.strip()):
        errors.append(f"{name}.street_edge لازم يكون نص زي Y=0 أو null")


def validate(doc):
    errors = []
    if not isinstance(doc, dict):
        return ["الملف مش كائن JSON"]
    unknown = set(doc) - TOP_KEYS
    if unknown:
        errors.append(f"مفاتيح غير معروفة: {sorted(unknown)}")
    for key in ("schema_version", "project_id", "status", "units", "codes", "site", "building", "assumptions", "revisions"):
        if key not in doc:
            errors.append(f"مفتاح مطلوب ناقص: {key}")
    if errors:
        return errors

    if doc["status"] not in ALLOWED_STATUS:
        errors.append(f"status غير مسموح: {doc['status']}")

    units = doc.get("units", {})
    for k in ("length", "force", "stress", "drawing_units"):
        if k not in units:
            errors.append(f"units.{k} ناقص")

    for code_key, code in (doc.get("codes") or {}).items():
        if code.get("status") == "verified" and not code.get("edition"):
            errors.append(f"codes.{code_key}: status=verified بدون إصدار محدد — ممنوع")

    for name in ("plot", "setbacks", "streets"):
        check_measured(f"site.{name}", doc["site"].get(name, {}), errors)
    check_measured("building.floors", doc["building"].get("floors", {}), errors)
    check_coordinate_system(doc["site"].get("coordinate_system", {}), errors)
    for name in ("structural_system", "floor_system"):
        check_system_choice(f"building.{name}", doc["building"].get(name, {}), errors)

    for i, a in enumerate(doc.get("assumptions") or []):
        if not a.get("source"):
            errors.append(f"assumptions[{i}]: افتراض بدون مصدر")
        if a.get("status") not in ("open_question", "provisional", "approved"):
            errors.append(f"assumptions[{i}]: status غير مسموح")
    if not doc.get("revisions"):
        errors.append("revisions: لازم مراجعة واحدة على الأقل")
    for i, r in enumerate(doc.get("revisions") or []):
        if not r.get("version") or not r.get("note"):
            errors.append(f"revisions[{i}]: نسخة أو ملاحظة ناقصة")
    return errors


def main(argv):
    if len(argv) != 2:
        print("الاستخدام: validate.py <project.json>")
        return 2
    with open(argv[1], encoding="utf-8") as f:
        doc = json.load(f)
    errors = validate(doc)
    if errors:
        print(f"FAIL — {len(errors)} مشكلة:")
        for e in errors:
            print("  -", e)
        return 1
    print(f"PASS — {argv[1]} مطابق للمخطط")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
