# -*- coding: utf-8 -*-
"""
قالب ٣ — من مقال لمقطع صوتي (MP3)
بتاخد ملف نصي (txt أو md) وتحوّله لملف صوتي واحد بجودة كويسة.

بيستخدم أدوات مجانية بس: edge-tts + FFmpeg
طريقة التشغيل:  py templates\03_article_to_audio.py
                أو دوس دبل كليك على run_03_article_to_audio.bat
"""

import os
import re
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

ARTICLE_FILE = "assets/article.txt"     # المقال بتاعك (txt أو md)
OUTPUT_MP3   = "output/article_audio.mp3"

VOICE = "ar-EG-SalmaNeural"   # أو ar-EG-ShakirNeural (صوت راجل)
RATE  = "+0%"                 # سرعة الكلام: "-10%" أهدى | "+10%" أسرع
PITCH = "+0Hz"                # طبقة الصوت: "-20Hz" أتقل | "+20Hz" أخف
VOLUME = "+0%"                # مستوى الصوت

MAX_CHARS  = 1800             # أقصى طول للجزء الواحد (سيبه زي ما هو)
ADD_PAUSE  = True             # وقفة قصيرة بين الأجزاء
OUTPUT_DIR = "output"

# ══════════════════════════════════════════════════════════════════════


def need(tool, hint):
    if shutil.which(tool) is None:
        print("[ناقص] مش لاقي " + tool + " على الجهاز.")
        print(hint)
        sys.exit(1)


def clean_text(raw):
    """بيشيل علامات الماركداون واللينكات عشان الصوت يطلع نضيف."""
    t = raw.replace("\r\n", "\n")
    t = re.sub(r"```.*?```", " ", t, flags=re.S)          # كتل الكود
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", t)           # الصور
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)        # اللينكات -> النص
    t = re.sub(r"https?://\S+", " ", t)                   # أي لينك فاضل
    t = re.sub(r"^[ \t]*[#>*\-+]+\s*", "", t, flags=re.M)  # عناوين ونقط
    t = re.sub(r"[*_~`]{1,3}", "", t)                     # تنسيق
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()


def split_chunks(text, limit):
    """بيقسم النص لجزئين من غير ما يقطع الجملة في نصها."""
    text = re.sub(r"\s+", " ", text).strip()
    sentences = re.split(r"(?<=[.!؟?؛:])\s+", text)
    chunks, cur = [], ""
    for s in sentences:
        if not s:
            continue
        if len(cur) + len(s) + 1 <= limit:
            cur = (cur + " " + s).strip()
        else:
            if cur:
                chunks.append(cur)
            if len(s) > limit:                     # جملة طويلة جدًا
                for i in range(0, len(s), limit):
                    chunks.append(s[i:i + limit])
                cur = ""
            else:
                cur = s
    if cur:
        chunks.append(cur)
    return [c for c in chunks if c.strip()]


def main():
    need("ffmpeg", "نصّبه من SETUP.md خطوة ٢، وبعدين اقفل الـ Terminal وافتحه تاني.")

    try:
        import edge_tts
    except ImportError:
        print("[ناقص] مكتبة edge-tts مش متنصبة.")
        print("نصبها بأمر:   py -m pip install --upgrade edge-tts")
        sys.exit(1)

    if not os.path.exists(ARTICLE_FILE):
        print("[خطأ] مش لاقي المقال: " + ARTICLE_FILE)
        print("حط ملف المقال في templates/assets/ وغيّر ARTICLE_FILE في أول الملف.")
        sys.exit(1)

    with open(ARTICLE_FILE, "r", encoding="utf-8", errors="ignore") as f:
        raw = f.read()

    text = clean_text(raw)
    if len(text) < 20:
        print("[خطأ] الملف فاضي أو فيه كلام قليل جدًا.")
        sys.exit(1)

    chunks = split_chunks(text, MAX_CHARS)
    words = len(text.split())
    print("المقال: %d كلمة، %d حرف، اتقسم لـ %d جزء." % (len(text), len(text), len(chunks)))
    print("الوقت المتوقع للصوت: حوالي %d دقيقة.\n" % max(1, round(words / 130)))

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    tmp = os.path.join(OUTPUT_DIR, "_temp_audio")
    os.makedirs(tmp, exist_ok=True)

    async def synth():
        for i, chunk in enumerate(chunks, 1):
            out = os.path.join(tmp, "part_%03d.mp3" % i)
            print("  [%d/%d] بحوّل جزء (%d حرف) ..." % (i, len(chunks), len(chunk)))
            comm = edge_tts.Communicate(chunk, VOICE, rate=RATE, pitch=PITCH, volume=VOLUME)
            await comm.save(out)

    try:
        asyncio.run(synth())
    except Exception as e:
        print("\n[خطأ] التحويل للصوت فشل: %s" % e)
        print("غالبًا المشكلة في الإنترنت. اتأكد إن النت شغال وجرّب تاني.")
        shutil.rmtree(tmp, ignore_errors=True)
        sys.exit(1)

    parts = sorted(os.path.join(tmp, f) for f in os.listdir(tmp) if f.endswith(".mp3"))
    if not parts:
        print("[خطأ] مفيش أجزاء صوت اتكونت.")
        sys.exit(1)

    print("\nبجمّع الأجزاء في ملف واحد ...")
    list_file = os.path.join(tmp, "list.txt")
    with open(list_file, "w", encoding="utf-8") as f:
        for p in parts:
            f.write("file '%s'\n" % os.path.basename(p).replace("'", "'\\''"))

    concat = os.path.join(tmp, "all.mp3")
    p = subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0",
                        "-i", list_file, "-c", "copy", concat],
                       capture_output=True)
    if p.returncode != 0 or not os.path.exists(concat):
        print("      (الدمج السريع مانفعش، بجرب طريقة تانية ...)")
        with open(list_file, "w", encoding="utf-8") as f:
            for x in parts:
                f.write("file '%s'\n" % os.path.basename(x))
        p = subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0",
                            "-i", list_file, "-c:a", "libmp3lame", "-b:a", "192k",
                            concat], capture_output=True)
        if p.returncode != 0:
            print("[خطأ] فشل دمج الأجزاء.")
            print(p.stderr.decode("utf-8", "ignore")[-800:])
            sys.exit(1)

    os.replace(concat, OUTPUT_MP3)
    shutil.rmtree(tmp, ignore_errors=True)

    dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "format=duration", "-of", "csv=p=0", OUTPUT_MP3],
                         capture_output=True, text=True)
    try:
        mins = float(dur.stdout.strip()) / 60.0
    except Exception:
        mins = 0.0

    size_mb = os.path.getsize(OUTPUT_MP3) / (1024 * 1024)
    print("\n✅ خلص! الملف الصوتي جاهز:")
    print("   " + os.path.abspath(OUTPUT_MP3))
    print("   المدة: %.1f دقيقة | الحجم: %.1f ميجا" % (mins, size_mb))


if __name__ == "__main__":
    main()
