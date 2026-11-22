# المرصد الآلي للطاقات المتجددة والمعايير الكهروضوئية

مرصد يومي يجمع مستجدات قطاع الطاقة المتجددة، ومعايير الاختبار الكهروضوئية، ومؤشرات الطقس والإشعاع الشمسي، ثم ينشئ تقريراً نصياً وصفحة ويب قابلة للنشر عبر GitHub Pages.

## الوظائف الحالية

- رصد أخبار الطاقة المتجددة والمشاريع في الجزائر.
- متابعة أخبار الطاقة الشمسية وتخزين الطاقة عالمياً.
- البحث عن مستجدات معايير IEC والاختبارات الكهروضوئية وISO/IEC 17025.
- جلب مؤشرات الطقس والإشعاع الشمسي عبر Open-Meteo.
- إنشاء أرشيف يومي بصيغة TXT داخل `archive/`.
- إنشاء لوحة HTML داخل `docs/index.html`.
- إرسال النشرة بالبريد الإلكتروني عند ضبط أسرار SMTP المطلوبة.
- تشغيل مجدول عبر GitHub Actions مع إمكانية التشغيل اليدوي.

## المتطلبات

- Python 3.11
- اتصال بالإنترنت
- الحزم الموجودة في `requirements.txt`

## التشغيل محلياً

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

Linux / macOS:

```bash
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

## إعداد البريد الإلكتروني (اختياري)

أضف المتغيرات التالية إلى بيئة التشغيل المحلية أو إلى GitHub Actions Secrets:

- `SENDER_EMAIL`
- `RECEIVER_EMAIL`
- `EMAIL_APP_PASSWORD`

لا تضع كلمات المرور أو رموز الوصول في ملفات المستودع. استخدم GitHub Secrets للإعدادات الحساسة.

## التشغيل الآلي

ملف سير العمل:

`.github/workflows/daily_agent.yml`

يعمل يومياً وفق جدول UTC المحدد في الملف، كما يمكن تشغيله يدوياً من تبويب Actions.

## بنية المستودع

```text
dailynews/
├── .github/
│   └── workflows/
│       └── daily_agent.yml
├── archive/
│   └── report_YYYY-MM-DD.txt
├── docs/
│   └── index.html
├── docs/architecture/
│   └── overview.md
├── main.py
├── requirements.txt
├── .gitignore
├── CONTRIBUTING.md
└── README.md
```

## ملاحظات تشغيلية

- مصادر الأخبار ونتائج البحث الخارجية قد تتغير أو تتوقف؛ لذلك يجب التعامل مع غياب النتائج باعتباره حالة تشغيل محتملة وليس دليلاً على عدم وجود أخبار.
- بيانات الطقس والإشعاع مؤشرات مصدرية وليست قياسات مخبرية معايرة.
- راجع جودة المصادر وروابط الأخبار قبل اعتماد أي معلومة في تقرير مهني.
- صفحة `docs/index.html` والأرشيف يتم تحديثهما بواسطة سير العمل.

## حالة المشروع

المستودع يحتوي على التطبيق الأساسي وسير عمل مجدول وأرشيف تقارير وصفحة HTML. التطوير المقترح موثق في `docs/architecture/overview.md`.
