# -*- coding: utf-8 -*-
"""
قالب ٢ — إعلان مكتبة (رأسي 9:16)
خلفية + اسم المكتبة + العرض + رقم التليفون + تعليق صوتي

بيستخدم أدوات مجانية بس: FFmpeg + edge-tts
طريقة التشغيل:  py templates\02_library_ad.py
                أو دوس دبل كليك على run_02_library_ad.bat

ملاحظة: النص العربي بيتكتب جوه الفيديو عن طريق ملف ترجمة (ASS) وبيترسم بـ FFmpeg،
عشان الحروف العربي تطلع موصولة صح ومظبوطة من اليمين للشمال.
"""

import os
import sys
import shutil
import asyncio
import subprocess

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

BASE = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE)

# ═══════════════════════════ عدّل من هنا بس ═══════════════════════════

LIBRARY_NAME = "مكتبة النور"
OFFER_LINE   = "خصم ٢٠ في المية على كل الكتب"
PHONE_LINE   = "اتصل بينا: 01012345678"
ADDRESS_LINE = "شارع الجمهورية - أسيوط"

VOICE_TEXT = ("مكتبة النور. عندنا كل الكتب اللي بتدور عليها، وأدوات مدرسية، "
              "وخصم عشرين في المية على كل الكتب. اتصل بينا دلوقتي، "
              "أو تعالى زورنا في شارع الجمهورية.")

VOICE        = "ar-EG-ShakirNeural"   # أو ar-EG-SalmaNeural
BACKGROUND   = ""                      # صورة خلفية (اختياري) — سيبها فاضية للون
BG_COLOR     = "0B3D2E"                # لون الخلفية لو مفيش صورة
TEXT_COLOR   = "FFFFFF"                # لون الكلام
ACCENT_COLOR = "F5C542"                # لون اسم المكتبة
FONT_NAME    = "Arial"                 # أي خط موجود على ويندوز
SIZE         = "1080x1920"
FPS          = 30
OUTPUT       = "output/library_ad.mp4"

# ══════════════════════════════════════════════════════════════════════


def run(cmd, step):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        print("\n[خطأ] " + step)
        print(p.stderr.decode("utf-8", "ignore")[-1200:])
        sys.exit(1)


def need(tool, hint):
    if shutil.which(tool) is None:
        print("[ناقص] مش لاقي " + tool + " على الجهاز.")
        print(hint)
        sys.exit(1)


def duration(path):
    p = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", path],
        capture_output=True, text=True)
    try:
        return float(p.stdout.strip())
    except Exception:
        return 0.0


def ass_color(hex_rgb, alpha="00"):
    """ASS بياخد اللون بترتيب BGR مش RGB."""
    h = hex_rgb.strip().lstrip("#")
    if len(h) != 6:
        h = "FFFFFF"
    r, g, b = h[0:2], h[2:4], h[4:6]
    return "&H%s%s%s%s" % (alpha, b, g, r)


def make_ass(path, total):
    w, h = SIZE.lower().split("x")
    w, h = int(w), int(h)
    name_end = max(2.0, total * 0.32)
    offer_end = max(4.0, total * 0.74)
    end = total

    lines = []
    lines.append("[Script Info]")
    lines.append("ScriptType: v4.00+")
    lines.append("PlayResX: %d" % w)
    lines.append("PlayResY: %d" % h)
    lines.append("WrapStyle: 0")
    lines.append("ScaledBorderAndShadow: yes")
    lines.append("")
    lines.append("[V4+ Styles]")
    lines.append("Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
                 "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
                 "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
                 "Alignment, MarginL, MarginR, MarginV, Encoding")
    # Alignment 2 = في النص تحت، و MarginV = المسافة من تحت
    # (الاسم، حجم الخط، اللون، عريض، حدود، ظل، المحاذاة، المسافة من تحت)
    styles = [
        ("Name",  int(h * 0.075), ACCENT_COLOR, -1, 6, 4, 2, int(h * 0.48)),
        ("Offer", int(h * 0.048), TEXT_COLOR,   -1, 5, 3, 2, int(h * 0.30)),
        ("Info",  int(h * 0.036), TEXT_COLOR,    0, 4, 3, 2, int(h * 0.15)),
        ("Addr",  int(h * 0.028), TEXT_COLOR,    0, 3, 2, 2, int(h * 0.08)),
    ]
    for nm, fs, col, bold, outline, shadow, align, margin in styles:
        lines.append("Style: %s,%s,%d,%s,&H000000FF,&H00101010,&H80000000,"
                     "%d,0,0,0,100,100,0,0,1,%d,%d,%d,70,70,%d,1"
                     % (nm, FONT_NAME, fs, ass_color(col), bold, outline, shadow,
                        align, margin))
    lines.append("")
    lines.append("[Events]")
    lines.append("Format: Layer, Start, End, Style, Name, MarginL, MarginR, "
                 "MarginV, Effect, Text")

    def t(sec):
        sec = max(0.0, sec)
        cs = int(round(sec * 100))
        hh, cs = divmod(cs, 360000)
        mm, cs = divmod(cs, 6000)
        ss, cs = divmod(cs, 100)
        return "%d:%02d:%02d.%02d" % (hh, mm, ss, cs)

    lines.append("Dialogue: 0,%s,%s,Name,,0,0,0,,{\\fad(600,400)}%s"
                 % (t(0.3), t(name_end), LIBRARY_NAME))
    lines.append("Dialogue: 0,%s,%s,Offer,,0,0,0,,{\\fad(500,400)}%s"
                 % (t(name_end), t(offer_end), OFFER_LINE))
    lines.append("Dialogue: 0,%s,%s,Info,,0,0,0,,{\\fad(500,400)}%s"
                 % (t(offer_end - 0.5), t(end), PHONE_LINE))
    if ADDRESS_LINE.strip():
        lines.append("Dialogue: 0,%s,%s,Addr,,0,0,0,,{\\fad(500,400)}%s"
                     % (t(offer_end - 0.5), t(end), ADDRESS_LINE))

    with open(path, "w", encoding="utf-8-sig") as f:
        f.write("\n".join(lines) + "\n")


def make_voice(text, voice, out):
    try:
        import edge_tts
    except ImportError:
        print("[ناقص] مكتبة edge-tts مش متنصبة.")
        print("نصبها بأمر:   py -m pip install --upgrade edge-tts")
        sys.exit(1)
    print("[١/٢] بحوّل الكلام لصوت ...")
    asyncio.run(edge_tts.Communicate(text, voice).save(out))


def main():
    need("ffmpeg", "نصّبه من SETUP.md خطوة ٢، وبعدين اقفل الـ Terminal وافتحه تاني.")
    need("ffprobe", "بييجي مع FFmpeg. أعد تنصيب FFmpeg من SETUP.md خطوة ٢.")

    os.makedirs(os.path.dirname(OUTPUT) or ".", exist_ok=True)
    tmp = os.path.join("output", "_temp_ad")
    os.makedirs(tmp, exist_ok=True)

    voice_path = os.path.join(tmp, "voice.mp3")
    make_voice(VOICE_TEXT, VOICE, voice_path)

    voice_len = duration(voice_path)
    if voice_len <= 0:
        print("[خطأ] مش قادر أقرا مدة الصوت.")
        sys.exit(1)
    total = voice_len + 2.0
    print("      مدة الإعلان: %.1f ثانية" % total)

    print("[٢/٢] برسم الفيديو ...")
    ass_path = os.path.join(tmp, "ad.ass")
    make_ass(ass_path, total)

    # بنشتغل من جوه الفولدر المؤقت عشان اسم ملف الترجمة يبقى بسيط
    # وميحصلش مشاكل لو مسار المشروع فيه مسافات
    abs_out = os.path.abspath(OUTPUT)
    abs_voice = os.path.abspath(voice_path)
    abs_bg = os.path.abspath(BACKGROUND) if BACKGROUND else ""
    os.chdir(tmp)

    w, h = SIZE.lower().split("x")
    w, h = int(w), int(h)

    if abs_bg and os.path.exists(abs_bg):
        bg = ["-loop", "1", "-i", abs_bg]
        vf = ("scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,"
              "zoompan=z='min(zoom+0.0006,1.10)':d=%d:s=%dx%d:fps=%d,"
              "eq=brightness=-0.10:saturation=0.9,"
              % (w * 2, h * 2, w * 2, h * 2, int(total * FPS), w, h, FPS))
    else:
        bg = ["-f", "lavfi", "-i",
              "color=c=0x%s:s=%dx%d:r=%d" % (BG_COLOR, w, h, FPS)]
        vf = ""

    vf += "ass=%s,format=yuv420p" % os.path.basename(ass_path)

    cmd = (["ffmpeg", "-y"] + bg +
           ["-i", abs_voice,
            "-vf", vf,
            "-map", "0:v", "-map", "1:a",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
            "-t", "%.3f" % total, abs_out])
    run(cmd, "فشل إنتاج الإعلان (اتأكد إن FFmpeg متنصب صح)")
    os.chdir(BASE)

    shutil.rmtree(tmp, ignore_errors=True)
    size_mb = os.path.getsize(OUTPUT) / (1024 * 1024)
    print("\n✅ خلص! الإعلان جاهز:")
    print("   " + os.path.abspath(OUTPUT))
    print("   المدة: %.1f ثانية | الحجم: %.1f ميجا" % (total, size_mb))


if __name__ == "__main__":
    main()
