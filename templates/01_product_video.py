# -*- coding: utf-8 -*-
"""
قالب ١ — فيديو منتج قصير (رأسي 9:16)
صور + تعليق صوتي + موسيقى (اختياري)  ->  ملف MP4 جاهز للنشر

بيستخدم أدوات مجانية بس: FFmpeg + edge-tts
طريقة التشغيل:  py templates\01_product_video.py
                أو دوس دبل كليك على run_01_product_video.bat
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
os.chdir(BASE)   # عشان المسارات النسبية تشتغل من أي مكان

# ═══════════════════════════ عدّل من هنا بس ═══════════════════════════

PRODUCT_NAME      = "قهوة عربية"

# الصور بالترتيب (حطها في templates/assets أو حط المسار الكامل)
IMAGES = [
    "assets/1.jpg",
    "assets/2.jpg",
    "assets/3.jpg",
]

# الكلام اللي هيقولوه في الفيديو
VOICE_TEXT = "جرب القهوة العربية الأصلية. طعمها بيتحس من أول رشفة، وريحتها تفتح النفس."

# لو عندك تسجيل بصوتك جاهز: حط مساره هنا وسيب VOICE_TEXT فاضي
VOICE_FILE = ""

# موسيقى خلفية (اختياري) — سيبها فاضية لو مش عايز
MUSIC_FILE = "assets/music_sample.mp3"   # موسيقى هادية جاهزة في assets (غيّرها بموسيقاك)

VOICE             = "ar-EG-SalmaNeural"   # أو ar-EG-ShakirNeural (صوت راجل)
SECONDS_PER_IMAGE = 4                      # كام ثانية لكل صورة (أقل تقدير)
SIZE              = "1080x1920"            # مقاس رأسي. للمربع: 1080x1080
FPS               = 30
SLOW_ZOOM         = True                   # زوم بطيء على الصور (يبان أفخم)
MUSIC_VOLUME      = 0.12                   # صوت الموسيقى تحت الكلام
OUTPUT            = "output/product_video.mp4"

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


def make_voice(text, voice, out):
    try:
        import edge_tts
    except ImportError:
        print("[ناقص] مكتبة edge-tts مش متنصبة.")
        print("نصبها بأمر:   py -m pip install --upgrade edge-tts")
        print("أو حط ملف صوت جاهز في المتغير VOICE_FILE.")
        sys.exit(1)
    print("[١/٣] بحوّل الكلام لصوت ...")
    asyncio.run(edge_tts.Communicate(text, voice).save(out))


def main():
    need("ffmpeg", "نصّبه من SETUP.md خطوة ٢، وبعدين اقفل الـ Terminal وافتحه تاني.")
    need("ffprobe", "بييجي مع FFmpeg. أعد تنصيب FFmpeg من SETUP.md خطوة ٢.")

    # ---- التحقق من الصور
    missing = [p for p in IMAGES if not os.path.exists(p)]
    if missing:
        print("[خطأ] الصور دي مش موجودة:")
        for m in missing:
            print("   - " + m)
        print("\nحط صورك في فولدر templates/assets وغيّر أسماءها في أول الملف.")
        sys.exit(1)

    os.makedirs(os.path.dirname(OUTPUT) or ".", exist_ok=True)
    tmp = os.path.join("output", "_temp")
    os.makedirs(tmp, exist_ok=True)

    # ---- ١) الصوت
    voice_path = os.path.join(tmp, "voice.mp3")
    if VOICE_FILE:
        if not os.path.exists(VOICE_FILE):
            print("[خطأ] ملف الصوت مش موجود: " + VOICE_FILE)
            sys.exit(1)
        shutil.copy(VOICE_FILE, voice_path)
        print("[١/٣] بستخدم ملف الصوت الجاهز: " + VOICE_FILE)
    else:
        if not VOICE_TEXT.strip():
            print("[خطأ] اكتب الكلام في VOICE_TEXT أو حط ملف في VOICE_FILE.")
            sys.exit(1)
        make_voice(VOICE_TEXT, VOICE, voice_path)

    voice_len = duration(voice_path)
    if voice_len <= 0:
        print("[خطأ] مش قادر أقرا مدة الصوت. جرّب تحويله لـ mp3 أو حط تسجيل تاني.")
        sys.exit(1)

    # ---- ٢) حساب المدد
    total = max(len(IMAGES) * SECONDS_PER_IMAGE, voice_len + 1.2)
    per_image = total / len(IMAGES)
    print("[٢/٣] الفيديو هيبقى %.1f ثانية (الصوت %.1f ثانية)" % (total, voice_len))

    w, h = SIZE.lower().split("x")
    w, h = int(w), int(h)
    frames = max(2, int(per_image * FPS))

    clips = []
    for i, img in enumerate(IMAGES, 1):
        clip = os.path.join(tmp, "clip_%02d.mp4" % i)
        vf = ("scale=%d:%d:force_original_aspect_ratio=increase,"
              "crop=%d:%d" % (w * 2, h * 2, w * 2, h * 2))
        if SLOW_ZOOM:
            vf += (",zoompan=z='min(zoom+0.0009,1.15)':d=%d:"
                   "x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
                   "s=%dx%d:fps=%d" % (frames, w, h, FPS))
        vf += ",format=yuv420p"

        cmd = ["ffmpeg", "-y", "-i", img, "-vf", vf,
               "-t", "%.3f" % per_image, "-r", str(FPS),
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
               "-pix_fmt", "yuv420p", "-an", clip]
        run(cmd, "فشل تجهيز الصورة: " + img)
        clips.append(clip)
        print("      صورة %d/%d تمام" % (i, len(IMAGES)))

    # ---- ٣) التركيب
    print("[٣/٣] بجمّع الفيديو ...")
    list_file = os.path.join(tmp, "list.txt")
    with open(list_file, "w", encoding="utf-8") as f:
        for c in clips:
            f.write("file '%s'\n" % os.path.abspath(c).replace("\\", "/"))

    silent = os.path.join(tmp, "silent.mp4")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_file,
         "-c", "copy", silent], "فشل دمج الصور")

    if MUSIC_FILE and os.path.exists(MUSIC_FILE):
        cmd = ["ffmpeg", "-y", "-i", silent, "-i", voice_path,
               "-stream_loop", "-1", "-i", MUSIC_FILE,
               "-filter_complex",
               "[1:a]apad[vo];[2:a]volume=%s[mu];[vo][mu]amix=inputs=2:duration=longest:dropout_transition=0[a]"
               % MUSIC_VOLUME,
               "-map", "0:v", "-map", "[a]",
               "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
               "-t", "%.3f" % total, OUTPUT]
        run(cmd, "فشل تركيب الصوت مع الفيديو")
    else:
        cmd = ["ffmpeg", "-y", "-i", silent, "-i", voice_path,
               "-map", "0:v", "-map", "1:a",
               "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
               "-t", "%.3f" % total, OUTPUT]
        run(cmd, "فشل تركيب الصوت مع الفيديو")

    shutil.rmtree(tmp, ignore_errors=True)

    size_mb = os.path.getsize(OUTPUT) / (1024 * 1024)
    print("\n✅ خلص! الفيديو جاهز:")
    print("   " + os.path.abspath(OUTPUT))
    print("   المدة: %.1f ثانية | الحجم: %.1f ميجا" % (total, size_mb))
    print("\nنصيحة: اسمع الفيديو قبل ما تنشره، وشوف الكلام ماشي مع الصور.")


if __name__ == "__main__":
    main()
