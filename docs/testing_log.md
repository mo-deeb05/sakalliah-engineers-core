# سجل الاختبارات

كل سطر: الاختبار، التاريخ، الأمر، النتيجة، ومن نفّذه. آخر تحديث: 16 ديسمبر 2026.

## التشغيل الأساسي — commit 7bd5904

الأمر: `python3 tests/run_all.py`
- في بيئة فيها `ezdxf` و`shapely`: **6 PASS + 0 PARTIAL + 0 FAIL، exit 0**.
- في بيئة ناقصة المكتبتين: **3 PASS + 3 PARTIAL + 0 FAIL**، والمشغّل بيعرضها PARTIAL صراحةً بدل ما يدمجها في «نجح». الـPARTIAL التلاتة: الارتدادات (shapely)، قالب DXF (ezdxf)، والتكامل (جزء DXF جواه).
- الرقمين دول متحققين بتشغيلين: بيئة كاملة، وبيئة اتحجب فيها استيراد `ezdxf` و`shapely` عن قصد. سطر الملخص بقى بصيغة «PASS + PARTIAL + FAIL» بدل «نجحوا».

| الاختبار | النتيجة | التفاصيل |
|---|---|---|
| `tests/structural/test_beam_simple.py` | PASS | كمرة 6 م بحمل 10 kN/m: R1=R2=30 kN، Mmax=45 kN·m، Vmax=30 kN، هبوط 0.156 مم |
| `tests/structural/test_section_props.py` | PASS | 300×600: A=180000 مم²، Ix=5.4e9، Iy=1.35e9، Zx=1.8e7 |
| `tests/architectural/test_setbacks.py` | PASS (PARTIAL لو shapely ناقصة) | 20×12 مع ارتدادات 3/2/2/2 → 120 م²، ومقارنة shapely، وارتداد بيقفل الأرض بيرفع خطأ |
| `tests/file_validation/test_dxf_template.py` | PASS (PARTIAL لو ezdxf ناقصة) | DXF من بيانات المشروع: 21 عنصرًا، وحدات متر، audit صفر أخطاء |
| `tests/file_validation/test_boq_formulas.py` | PASS | الخلايا معادلات حقيقية (=B2*C2*D2*E2) والإجمالي =SUM |
| `tests/integration/test_end_to_end.py` | PASS (PARTIAL لو ezdxf ناقصة) | نفس البيانات أنتجت إطار DXF 20×12 وكمية بلاطة 48 م³ بدون تعارض |

## فحص المخطط — Patch T-02 (commit اللي جواه التعديل ده)

الأمر: `python3 core/project_schema/validate.py <file>`
- `projects/calibration_project/project.json` (نسخة البيانات 0.2.0): **PASS**، exit 0.
- `templates/project/project.template.json`: **PASS**، exit 0.
- `project.json` (قالب الجذر): **PASS**، exit 0.

### فحص سلبي موثق (المفروض يفشل، وفشل فعلًا)

كل حالة نسخة من ملف المعايرة اتعدلت فيها قيمة واحدة، والأمر واحد: `python3 core/project_schema/validate.py /tmp/neg/N-0X.json`

| # | الحالة | النتيجة المتوقعة | النتيجة الفعلية |
|---|---|---|---|
| N-01 | `building.structural_system` بحالة `verified` و`source: null` | FAIL | FAIL — «status=verified بدون source — ممنوع»، exit 1 |
| N-02 | `building.floor_system` بحالة `assumed` و`value: null` | FAIL | FAIL — «status=assumed بدون value — ممنوع»، exit 1 |
| N-03 | `building.floor_system` بحالة `approved` (حالة غير مسموحة) | FAIL | FAIL — «status غير مسموح (approved)»، exit 1 |
| N-04 | `site.plot.source` نص مسافات `"   "` | FAIL | FAIL — «source فاضي بمسافات — ممنوع»، exit 1 |

مفيش أي حالة من الأربعة عدّت. الملفات الأصلية اللي اتولدت منها الحالات في `/tmp/neg/` (مش جزء من المستودع، وأي حد يعيدها بتعديل القيمة المذكورة).

## التحقق من الريموت

- clone نضيف من `https://github.com/mo-deeb05/sakalliah-engineers-core` في مجلد منفصل، والاختبارات جواه 6 PASS وexit 0 (commit d925ae2، واتكرر على 7bd5904).
- 24 ملف على الريموت (GitHub tree API).

## اختبارات فاشلة أو غير متحققة (مسجلة، مش محذوفة)

| # | التاريخ | الاختبار | النتيجة | التفسير | القرار |
|---|---|---|---|---|---|
| F-01 | 2026-12-16 | concreteproperties: مقطع 300×600، 3 أسياخ 25 | 357.5 kN·m مقابل 305.6 يدوي (17%)، ومحور متعادل 103.6 مقابل 157 مم | مش متفسر بعد | تجميد الأداة (D-004) |
| F-02 | 2026-12-16 | handcalcs: رندر كشف حساب | خطأ في واجهة الرندر | محتاجة IPython | غير متحققة |
| F-03 | 2026-12-16 | فتح DXF في AutoCAD | **لم يُنفذ** | مفيش AutoCAD في بيئة الفريق | يتحقق عند صاحب المشروع |
| F-04 | 2026-12-16 | استيراد E2K في ETABS | **لم يُنفذ** | مفيش ETABS ولا ويندوز | يتحقق عند صاحب المشروع |

## ملاحظات على نطاق الاختبار
- كل الاختبارات دي مسائل صغيرة مغلقة الحل. نجاحها لا يثبت القدرة على تحليل مبنى متعدد الأدوار.
- مفيش أي مخرج هنا معتمد للتنفيذ.

## اختبار دورة push/pull
استنساخ من مستودع محلي، تعديل، commit، push، ثم سحب في الأصل: نجح (16 ديسمبر 2026). وبعدها اتعمل نفس الدورة على الريموت الحقيقي.
