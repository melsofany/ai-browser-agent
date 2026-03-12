# AI Browser Agent Platform

منصة وكيل ذكاء اصطناعي مستقلة تعتمد على **AutoGen** و **Browser Use** و **Open Interpreter**، مع واجهة ويب للتحكم عن بعد من الهاتف المحمول.

## المميزات الرئيسية

- **نظام وكلاء متعدد** باستخدام AutoGen للتواصل والتنسيق
- **التحكم في المتصفح** باستخدام Browser Use و Playwright
- **تنفيذ أوامر الطرفية** عبر Open Interpreter
- **واجهة ويب متجاوبة** للتحكم من الهاتف المحمول
- **خادم FastAPI** مع نقاط نهاية API قوية
- **Docker و Render** للنشر التلقائي
- **تخزين آمن** للملفات على Amazon S3
- **نظام إخطارات** للمالك عند اكتمال المهام

## البنية المعمارية

```
ai-browser-agent/
├── agent/                    # نظام الوكلاء المتعددة
│   ├── planner_agent.py     # تحليل وتخطيط المهام
│   ├── execution_agent.py   # تنفيذ المهام
│   └── browser_agent.py     # التحكم في المتصفح
├── browser/                 # أدوات التحكم في المتصفح
│   ├── browser_controller.py
│   └── browser_tools.py
├── system/                  # التحكم في النظام
│   ├── terminal_controller.py
│   └── file_controller.py
├── config/                  # إعدادات التطبيق
│   └── settings.py
├── api/                     # خادم FastAPI
│   ├── server.py
│   └── routes.py
├── client/                  # واجهة React الويب
├── main.py                  # نقطة الدخول
├── requirements.txt         # التبعيات
├── Dockerfile              # تغليف Docker
└── README.md               # هذا الملف
```

## المتطلبات

- Python 3.11+
- Docker و Docker Compose
- Node.js 18+ (للواجهة الأمامية)
- GitHub Token
- Render API Key

## التثبيت المحلي

### 1. استنساخ المستودع

```bash
git clone https://github.com/yourusername/ai-browser-agent.git
cd ai-browser-agent
```

### 2. إعداد متغيرات البيئة

```bash
cp .env.example .env
# عدّل .env بمفاتيحك الخاصة
```

### 3. تثبيت التبعيات

```bash
# تثبيت تبعيات Python
pip install -r requirements.txt

# تثبيت متصفح Playwright
playwright install chromium

# تثبيت تبعيات Node.js (للواجهة الأمامية)
cd client && npm install && cd ..
```

### 4. تشغيل التطبيق

#### الطريقة الأولى: تشغيل مباشر

```bash
python main.py
```

#### الطريقة الثانية: Docker

```bash
docker-compose up --build
```

سيكون التطبيق متاحاً على `http://localhost:8000`

## نقاط النهاية API

### 1. إنشاء مهمة جديدة

**POST** `/task`

```bash
curl -X POST http://localhost:8000/task \
  -H "Content-Type: application/json" \
  -d '{
    "description": "افتح موقع Google وابحث عن Python",
    "priority": "normal"
  }'
```

**الرد:**
```json
{
  "task_id": "task_a1b2c3d4",
  "status": "planning",
  "description": "افتح موقع Google وابحث عن Python",
  "created_at": "2024-03-12T10:30:00"
}
```

### 2. الحصول على حالة المهمة

**GET** `/status/{task_id}`

```bash
curl http://localhost:8000/status/task_a1b2c3d4
```

**الرد:**
```json
{
  "task_id": "task_a1b2c3d4",
  "status": "executing",
  "progress": 50,
  "steps_completed": [1, 2],
  "current_step": "navigate",
  "estimated_completion": "2024-03-12T10:35:00"
}
```

### 3. الحصول على السجلات

**GET** `/logs?task_id=task_a1b2c3d4&limit=50`

```bash
curl "http://localhost:8000/logs?task_id=task_a1b2c3d4&limit=50"
```

**الرد:**
```json
[
  {
    "timestamp": "2024-03-12T10:30:00",
    "level": "INFO",
    "message": "Task created: task_a1b2c3d4",
    "task_id": "task_a1b2c3d4"
  },
  {
    "timestamp": "2024-03-12T10:30:05",
    "level": "INFO",
    "message": "Analyzing task",
    "task_id": "task_a1b2c3d4"
  }
]
```

### 4. قائمة جميع المهام

**GET** `/tasks?status=completed&limit=50`

```bash
curl "http://localhost:8000/tasks?status=completed&limit=50"
```

### 5. تفاصيل المهمة

**GET** `/task/{task_id}`

```bash
curl http://localhost:8000/task/task_a1b2c3d4
```

## الواجهة الويب

الواجهة الأمامية متوفرة على `http://localhost:3000` (أثناء التطوير)

### الميزات:

- صندوق إدخال المهام
- عرض السجلات في الوقت الفعلي
- حالة الوكلاء
- سجل المهام
- النتائج والملفات المُنشأة

## نشر على Render

### 1. إنشاء مستودع GitHub

```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/yourusername/ai-browser-agent.git
git push -u origin main
```

### 2. نشر على Render

```bash
# استخدم Render Dashboard أو CLI
render deploy
```

### 3. إعداد متغيرات البيئة على Render

- `GITHUB_TOKEN`
- `RENDER_API_KEY`
- `AWS_ACCESS_KEY_ID`
- `AWS_SECRET_ACCESS_KEY`
- `AWS_S3_BUCKET`

## أمثلة الاستخدام

### مثال 1: فتح موقع وقراءة المحتوى

```bash
curl -X POST http://localhost:8000/task \
  -H "Content-Type: application/json" \
  -d '{
    "description": "افتح https://example.com واقرأ العنوان الرئيسي"
  }'
```

### مثال 2: تسجيل الدخول إلى موقع

```bash
curl -X POST http://localhost:8000/task \
  -H "Content-Type: application/json" \
  -d '{
    "description": "سجل الدخول إلى حسابي على GitHub باستخدام البيانات المخزنة"
  }'
```

### مثال 3: إنشاء ملف كود

```bash
curl -X POST http://localhost:8000/task \
  -H "Content-Type: application/json" \
  -d '{
    "description": "أنشئ ملف Python يطبع Hello World"
  }'
```

## البنية التقنية

### الوكلاء:

1. **Planner Agent**: يحلل المهام ويقسمها إلى خطوات
2. **Execution Agent**: ينفذ الخطوات ويدير سير العمل
3. **Browser Agent**: يتحكم في المتصفح ويستخرج البيانات

### التكاملات:

- **AutoGen**: لتنسيق الوكلاء المتعددة
- **Playwright**: للتحكم في المتصفح
- **Open Interpreter**: لتنفيذ أوامر الطرفية
- **FastAPI**: لخادم الويب
- **React**: للواجهة الأمامية
- **Amazon S3**: لتخزين الملفات

## الأمان

- استخدم متغيرات البيئة لتخزين المفاتيح السرية
- لا تحفظ بيانات المستخدمين الحساسة في السجلات
- استخدم HTTPS في الإنتاج
- قيّد الوصول إلى نقاط النهاية API

## استكشاف الأخطاء

### المشكلة: المتصفح لا يبدأ

**الحل:**
```bash
playwright install chromium
playwright install-deps
```

### المشكلة: خطأ في الاتصال بـ Render

**الحل:** تحقق من صحة `RENDER_API_KEY` وأنه نشط

### المشكلة: المهام لا تنفذ

**الحل:** تحقق من السجلات:
```bash
curl http://localhost:8000/logs
```

## المساهمة

نرحب بالمساهمات! يرجى:

1. عمل Fork للمستودع
2. إنشاء فرع للميزة الجديدة
3. الالتزام بالتغييرات
4. فتح Pull Request

## الترخيص

MIT License

## الدعم

للمساعدة والدعم:
- فتح Issue على GitHub
- التواصل عبر البريد الإلكتروني

## الخارطة الطريقية

- [ ] دعم المزيد من المتصفحات (Firefox, Safari)
- [ ] تحسين نموذج LLM للتحليل
- [ ] واجهة ويب متقدمة مع لوحة معلومات
- [ ] دعم المهام المتزامنة
- [ ] نظام إدارة المشاريع المتكامل
- [ ] دعم الإضافات والبرامج المساعدة

---

**تم إنشاؤه بواسطة:** فريق Manus AI  
**آخر تحديث:** 2024-03-12
