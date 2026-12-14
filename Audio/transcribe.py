#!/usr/bin/env python3
"""تفريغ ملف صوت أو فيديو لنص + ملف ترجمة SRT باستخدام faster-whisper.

الاستخدام:
    python Audio/transcribe.py input/narration.wav --language ar --model small

بيطلع ملفين: <الاسم>.srt و <الاسم>.txt
"""

import argparse
import os
import sys


def srt_time(seconds: float) -> str:
    """تحويل الثواني لصيغة SRT: 00:01:23,456"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int(round((seconds - int(seconds)) * 1000))
    if millis == 1000:  # حماية من التقريب
        secs += 1
        millis = 0
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def main() -> None:
    parser = argparse.ArgumentParser(description="تفريغ صوت/فيديو لنص وترجمة SRT")
    parser.add_argument("input", help="مسار ملف الصوت أو الفيديو")
    parser.add_argument("--out", default=None, help="مسار ملف SRT الناتج")
    parser.add_argument("--model", default="small", help="small / base / medium (افتراضي: small)")
    parser.add_argument("--language", default=None, help="ar / en ... (اتركه فاضي للكشف التلقائي)")
    parser.add_argument("--device", default="cpu", choices=["cpu", "cuda"])
    args = parser.parse_args()

    if not os.path.exists(args.input):
        sys.exit(f"الملف مش موجود: {args.input}")

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("محتاج تثبت المكتبة الأول: pip install faster-whisper")

    compute_type = "int8" if args.device == "cpu" else "float16"
    model = WhisperModel(args.model, device=args.device, compute_type=compute_type)

    segments, info = model.transcribe(
        args.input,
        language=args.language,
        vad_filter=True,
        beam_size=5,
    )

    base = os.path.splitext(args.input)[0]
    srt_path = args.out or base + ".srt"
    txt_path = os.path.splitext(srt_path)[0] + ".txt"
    os.makedirs(os.path.dirname(os.path.abspath(srt_path)) or ".", exist_ok=True)

    blocks = []
    with open(txt_path, "w", encoding="utf-8") as txt:
        for index, segment in enumerate(segments, start=1):
            text = segment.text.strip()
            if not text:
                continue
            blocks.append(
                f"{index}\n{srt_time(segment.start)} --> {srt_time(segment.end)}\n{text}\n"
            )
            txt.write(text + "\n")
            print(f"[{srt_time(segment.start)}] {text}")

    with open(srt_path, "w", encoding="utf-8") as srt:
        srt.write("\n".join(blocks))

    print(f"\nتم إنشاء: {srt_path}")
    print(f"و: {txt_path}")
    print(f"اللغة المكتشفة: {info.language} بنسبة {info.language_probability:.0%}")


if __name__ == "__main__":
    main()
