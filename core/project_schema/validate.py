#!/usr/bin/env python3
"""فاحص project.json بدون أي مكتبة خارجية.

بيرفض:
- أي مفتاح مش معروف في المخطط.
- أي قيمة هندسية من غير مصدر (status=verified وsource فاضي).
- أي إصدار كود بحالة verified من غير إصدار مذكور.
- أي مراجعة (revision) من غير نسخة أو ملاحظة.

الاستخدام: python3 validate.py <path-to-project.json>
"""
import json
import sys

ALLOWED_STATUS = {"template", "draft", "data_frozen", "review", "approved_for_test_only"}
MEASURED_STATUS = {"verified", "assumed", "unavailable"}
TOP_KEYS = {"schema_version", "project_id", "project_name", "status", "units", "codes",
            "site", "building", "client_requirements", "assumptions", "revisions"}


def check_measured(name, node, errors):
    if not isinstance(node, dict):
        errors.append(f"{name}: لازم يكون كائن")
        return
    st = node.get("status")
    if st not in MEASURED_STATUS:
        errors.append(f"{name}: status غير مسموح ({st})")
    if st == "verified" and not node.get("source"):
        errors.append(f"{name}: status=verified بدون source — ممنوع")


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
