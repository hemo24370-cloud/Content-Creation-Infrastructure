# التنصيب على ويندوز — خطوة بخطوة

الترتيب مهم. خلّص كل خطوة وجرّب الأمر بتاعها قبل ما تروح للي بعدها.
الوقت المتوقع: ٢٠–٣٠ دقيقة (أول مرة).

---

## الخطوة ١: Python

**ليه؟** عشان تشغّل القوالب اللي في `templates/`.

1. افتح: https://www.python.org/downloads/windows/
2. نزّل **أحدث إصدار Python 3** (زرار Download Windows installer 64-bit).
3. **مهم جدًا:** في أول شاشة في التنصيب، علّم على ✅ **Add python.exe to PATH** قبل ما تدوس Install.
4. بعد ما يخلص، اقفل الـ Terminal وافتحه من جديد، واكتب:

```
py --version
```

المفروض يطلعلك رقم إصدار، زي `Python 3.14.x`. لو طلع خطأ، شوف قسم "لو حصلت مشكلة" تحت.

---

## الخطوة ٢: FFmpeg

**ليه؟** ده المحرّك اللي بيقص وبيجمع وبيحوّل الفيديو والصوت. كل القوالب بتعتمد عليه.

**الطريقة الأسهل (أمر واحد):** افتح PowerShell واكتب:

```
winget install Gyan.FFmpeg
```

**أو يدوي:**

1. افتح https://www.gyan.dev/ffmpeg/builds/
2. نزّل `ffmpeg-release-essentials.zip`
3. فك الضغط في `C:\ffmpeg` (يعني يبقى عندك `C:\ffmpeg\bin\ffmpeg.exe`).
4. ضيف `C:\ffmpeg\bin` للـ PATH:
   - اكتب في بحث ويندوز: `env` → افتح **Edit the system environment variables**
   - دوس **Environment Variables**
   - في خانة **User variables** اختار `Path` → **Edit** → **New** → الصق `C:\ffmpeg\bin` → **OK** في كل الشاشات.
5. اقفل الـ Terminal وافتحه من جديد، واكتب:

```
ffmpeg -version
```

المفروض يطلعلك أول سطر فيه كلمة `ffmpeg version`.

---

## الخطوة ٣: edge-tts (تحويل النص لصوت)

**ليه؟** القوالب بتستخدمه عشان تعمل التعليق الصوتي بالعربي.

```
py -m pip install --upgrade edge-tts
```

جرّب إن الأصوات العربي موجودة:

```
edge-tts --list-voices | findstr ar-EG
```

المفروض تشوف `ar-EG-SalmaNeural` (صوت بنت) و`ar-EG-ShakirNeural` (صوت راجل).

> ملاحظة: edge-tts بيستخدم خدمة الصوت المجانية بتاعة مايكروسوفت، فمحتاج **إنترنت** وقت التحويل. مجاني وبدون أي مفتاح.

---

## الخطوة ٤: Git و GitHub Desktop (للرفع على GitHub)

**ليه؟** عشان ترفع الفولدر على GitHub من غير أوامر معقّدة.

1. نزّل Git من https://git-scm.com/download/win (دوس Next في كل الخطوات).
2. نزّل **GitHub Desktop** من https://desktop.github.com (ده أسهل طريقة للمبتدئ: بتسحب الفولدر وبتدوس Publish).

جرّب:

```
git --version
```

---

## الخطوة ٥: Ollama (الذكاء الاصطناعي على جهازك)

**ليه؟** توليد الأفكار وكتابة السكريبت، مجانًا وبدون إنترنت بعد التحميل.

1. نزّل من https://ollama.com/download (اختار Windows).
2. بعد التنصيب، افتح PowerShell واكتب:

```
ollama pull llama3.2:3b
```

ده موديل صغير بيشتغل على أي جهاز تقريبًا. لو جهازك كويس (رام ١٦ جيجا أو أكتر) جرّب موديل أقوى في العربي:

```
ollama pull qwen2.5:7b
```

3. جرّب تشغّله:

```
ollama run llama3.2:3b
```

اكتبله "السلام عليكم" ولو رد عليك يبقى تمام. تكتب `/bye` عشان تخرج.

> الموديلات بتحتاج مساحة: من ٢ لـ ٥ جيجا للموديل الواحد.

---

## الخطوة ٦ (اختياري): أدوات إضافية

| الأداة | الأمر أو اللينك |
|---|---|
| تفريغ الصوت لنص (أسرع) | `py -m pip install faster-whisper` |
| معالجة الصور بالكود | `py -m pip install pillow` |
| إزالة خلفية الصور | `py -m pip install rembg` |
| Audacity (تعديل صوت) | https://www.audacityteam.org/download/ |
| ComfyUI (توليد صور) | https://github.com/Comfy-Org/ComfyUI/releases — نزّل `ComfyUI_windows_portable` وفك الضغط وشغّل `run_nvidia_gpu.bat` |
| pyvideotrans (ترجمة ودبلجة) | https://github.com/jianchang512/pyvideotrans/releases — نزّل نسخة ويندوز الجاهزة |
| SubtitleEdit (ترجمة) | https://github.com/SubtitleEdit/subtitleedit/releases |
| HandBrake (ضغط فيديو) | https://handbrake.fr/downloads.php |

---

## الخطوة ٧: جرّب أول قالب

1. نزّل المستودع ده (Code → Download ZIP) وفك الضغط.
2. افتح الـ Terminal جوه فولدر المستودع (دوس Shift + كليك يمين في الفولدر → Open PowerShell window here).
3. جرّب أسهل قالب (بيحوّل نص لمقال لصوت):

```
py templates\03_article_to_audio.py
```

4. أول مرة هيطلب منك تعدّل مسار المقال جوه الملف. افتح الملف بأي محرر (Notepad كفاية)، عدّل المتغيرات اللي في أول ١٠ سطور، احفظ، وشغّل تاني.
5. هتلاقي الناتج في فولدر `output/`.

---

## لو حصلت مشكلة

| الرسالة | الحل |
|---|---|
| `'ffmpeg' is not recognized` | FFmpeg مش في الـ PATH. اتبع الخطوة ٢ تاني، وبعد ما تعدّل الـ PATH **اقفل الـ Terminal وافتحه من جديد**. |
| `'py' is not recognized` | استخدم `python` بدل `py`، أو أعد تنصيب Python وعلّم على "Add python.exe to PATH". |
| `No such file or directory: assets/1.jpg` | تأكد إنك شغّال من جوه فولدر المستودع، وإن الصور موجودة في `templates/assets/`. |
| `edge-tts` بيهنج أو بيفشل | محتاج إنترنت. جرّب تاني، ولو الشبكة عليها VPN اقفله. |
| `pip is not recognized` | استخدم `py -m pip` بدل `pip`. |
| الفيديو بيطلع أسود أو صوت مقطوع | اتأكد إن الصور بصيغة `jpg` أو `png`، وإن اسم الملف مكتوب صح. |
| الموديل بطيء جدًا | جرّب موديل أصغر (`llama3.2:3b`) أو اقفل البرامج التانية. |

---

## نصائح سريعة

- **استخدم PowerShell** مش CMD — الأوامر هنا مكتوبة له.
- **اقفل الـ Terminal وافتحه** بعد أي تنصيب بيعدّل الـ PATH.
- لو الأمر طلع خطأ، **انسخ الرسالة كلها** وابحث عنها — أغلب المشاكل محلولة قبل كده.
