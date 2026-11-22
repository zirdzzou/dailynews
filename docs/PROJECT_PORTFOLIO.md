# خريطة مشاريع Zirdzzou — GitHub Portfolio

هذه وثيقة تخطيط للمستودعات المقترحة. لا يعني إدراج مشروع هنا أنه موجود بالفعل أو أن شيفرته رُفعت إلى GitHub.

## المستودعات الحالية التي تم التحقق منها

| المستودع | الحالة | الإجراء |
|---|---|---|
| `dailynews` | خاص، يحتوي تطبيق Python وGitHub Actions وأرشيفاً وصفحة HTML | الحفاظ عليه وتطويره |
| `ze12633` | عام، README صغير فقط | عدم إعادة استخدامه قبل تحديد الغرض |

## المستودعات المقترحة

### 1. PVTP-Professional

منصة إدارة اختبارات الألواح الكهروضوئية، نتائج I–V/P–V، التقارير، الأرشفة، وسير عمل الاختبارات.

```text
PVTP-Professional/
├── .github/workflows/
├── docs/
│   ├── architecture/
│   ├── procedures/
│   └── user-guide/
├── src/pvtp/
│   ├── app/
│   ├── tests/
│   ├── reporting/
│   ├── storage/
│   └── standards/
├── tests/
├── assets/
├── examples/
├── pyproject.toml
├── README.md
└── CHANGELOG.md
```

### 2. PVTP-Integrated-DAQ

تطبيق جمع بيانات وواجهة ربط مع أجهزة المختبر. يجب فصل طبقة الأجهزة عن الواجهة والتحليل.

```text
PVTP-Integrated-DAQ/
├── docs/
│   ├── hardware/
│   ├── protocols/
│   └── safety/
├── src/pvtp_daq/
│   ├── drivers/
│   ├── transports/
│   ├── acquisition/
│   ├── channels/
│   ├── storage/
│   └── ui/
├── tests/
│   ├── unit/
│   └── hardware_simulation/
├── configs/
├── examples/
├── pyproject.toml
└── README.md
```

يجب توفير محاكيات للأجهزة في الاختبارات؛ لا تُشغّل مخارج الأحمال تلقائياً عند بدء التطبيق.

### 3. Universal-Python-EXE-Builder

أداة لبناء تطبيقات Python التنفيذية وإدارة إعدادات PyInstaller والاعتماديات.

```text
Universal-Python-EXE-Builder/
├── docs/
├── src/exe_builder/
│   ├── scanners/
│   ├── environments/
│   ├── builders/
│   ├── profiles/
│   ├── validation/
│   └── ui/
├── templates/
├── tests/
├── examples/
├── scripts/
├── pyproject.toml
└── README.md
```

### 4. PV-Metrology-Toolkit

أدوات المترولوجيا، ميزانيات عدم اليقين، التكرارية، المعايرة، والتوثيق الداعم لنظام الجودة.

```text
PV-Metrology-Toolkit/
├── docs/
│   ├── methodology/
│   ├── uncertainty/
│   └── validation/
├── src/pv_metrology/
│   ├── uncertainty/
│   ├── calibration/
│   ├── statistics/
│   ├── traceability/
│   └── reporting/
├── tests/
├── examples/
├── data_samples/
├── pyproject.toml
└── README.md
```

يجب توثيق المعادلات والافتراضات ومصادر التوزيعات ومعاملات الحساسية، وعدم تقديم الأداة بديلاً عن إجراءات المختبر المعتمدة.

### 5. PV-Image-Analysis

تحليل صور EL والصور الحرارية IR وتوثيق العيوب.

```text
PV-Image-Analysis/
├── docs/
├── src/pv_image_analysis/
│   ├── io/
│   ├── preprocessing/
│   ├── electroluminescence/
│   ├── thermography/
│   ├── defects/
│   └── visualization/
├── tests/
├── sample_data/
├── notebooks/
├── models/
└── README.md
```

لا ترفع صوراً مخبرية سرية أو بيانات تعريفية دون تصريح. افصل نتائج الكشف الآلي عن قرار الفاحص.

### 6. Scientific-Data-Analyzer

منصة عامة لاستيراد وتحليل بيانات CSV وExcel، الإحصاء، التصوير البياني، والتقارير.

```text
Scientific-Data-Analyzer/
├── docs/
├── src/scientific_analyzer/
│   ├── importers/
│   ├── cleaning/
│   ├── statistics/
│   ├── visualization/
│   ├── exports/
│   └── ui/
├── tests/
├── examples/
├── notebooks/
└── README.md
```

### 7. Personal-Finance-Analyzer

تحليل المصروفات الشخصية والميزانية والاتجاهات الشهرية، مع حماية البيانات محلياً.

```text
Personal-Finance-Analyzer/
├── docs/
├── src/finance_analyzer/
│   ├── imports/
│   ├── categorization/
│   ├── budgets/
│   ├── analytics/
│   ├── reports/
│   └── ui/
├── tests/
├── sample_data/
├── exports/
└── README.md
```

لا ترفع كشوفاً مصرفية أو بيانات مالية شخصية حقيقية إلى مستودع عام.

### 8. zirdzzou.github.io

مستودع صفحة GitHub Pages الشخصية، ويُنشأ فقط إذا رغبت في نشر Portfolio عام.

```text
zirdzzou.github.io/
├── assets/
│   ├── css/
│   ├── images/
│   └── js/
├── projects/
├── index.html
├── README.md
└── CNAME
```

## قواعد مشتركة

- استخدم `pyproject.toml` لإدارة الحزم والأدوات حيثما كان ذلك مناسباً.
- أضف اختبارات وحدات واختبارات تكامل.
- افصل `src/` عن `tests/`.
- استخدم GitHub Actions للفحص والاختبار والبناء.
- استخدم Issues وPull Requests لتتبع التغييرات.
- لا ترفع ملفات `.env` أو كلمات المرور أو مفاتيح API.
- اختر الترخيص بعد تحديد ما إذا كان المشروع سيبقى خاصاً أو سيُنشر كمصدر مفتوح.
- احتفظ بالبيانات الحقيقية للمختبر خارج المستودعات العامة، واستخدم بيانات اختبار منزوعة الهوية.
