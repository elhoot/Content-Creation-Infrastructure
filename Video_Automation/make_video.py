#!/usr/bin/env python3
"""بناء فيديو من صور + تعليق صوتي باستخدام MoviePy، مع حرق ترجمة اختيارية.

الاستخدام:
    python Video_Automation/make_video.py input/images input/narration.wav output/video.mp4 \
        --srt output/subtitles.srt

محتاج: pip install "moviepy>=2.0"
"""

import argparse
import glob
import os
import subprocess
import sys


def fit(clip, width: int, height: int):
    """تحجيم الصورة لتناسب الإطار مع الحفاظ على النسبة."""
    if clip.h / clip.w > height / width:
        return clip.resized(height=height)
    return clip.resized(width=width)


def main() -> None:
    parser = argparse.ArgumentParser(description="تجميع صور + صوت في فيديو")
    parser.add_argument("images_dir", help="مجلد الصور (jpg/png)")
    parser.add_argument("narration", help="ملف التعليق الصوتي")
    parser.add_argument("output", help="مسار الفيديو الناتج")
    parser.add_argument("--srt", default=None, help="ملف ترجمة SRT لحرقه على الفيديو")
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    parser.add_argument("--fps", type=int, default=30)
    args = parser.parse_args()

    try:
        from moviepy import AudioFileClip, ColorClip, CompositeVideoClip, ImageClip, concatenate_videoclips
    except ImportError:
        sys.exit('محتاج تثبت MoviePy الأول: pip install "moviepy>=2.0"')

    files = sorted(
        glob.glob(os.path.join(args.images_dir, "*.jpg"))
        + glob.glob(os.path.join(args.images_dir, "*.jpeg"))
        + glob.glob(os.path.join(args.images_dir, "*.png"))
    )
    if not files:
        sys.exit(f"مفيش صور في: {args.images_dir}")
    if not os.path.exists(args.narration):
        sys.exit(f"ملف الصوت مش موجود: {args.narration}")

    audio = AudioFileClip(args.narration)
    per_image = max(audio.duration / len(files), 0.5)
    print(f"{len(files)} صورة × {per_image:.1f} ثانية = {audio.duration:.1f} ثانية")

    clips = []
    for path in files:
        image = ImageClip(path).with_duration(per_image)
        background = ColorClip((args.width, args.height), color=(0, 0, 0)).with_duration(per_image)
        clips.append(
            CompositeVideoClip(
                [background, fit(image, args.width, args.height).with_position("center")],
                size=(args.width, args.height),
            )
        )

    video = concatenate_videoclips(clips, method="compose").with_audio(audio)

    os.makedirs(os.path.dirname(os.path.abspath(args.output)) or ".", exist_ok=True)
    base_path = args.output if not args.srt else args.output.replace(".mp4", "-base.mp4")

    video.write_videofile(
        base_path,
        fps=args.fps,
        codec="libx264",
        audio_codec="aac",
        preset="veryfast",
        threads=4,
    )
    video.close()
    audio.close()

    if args.srt:
        subtitle_filter = f"subtitles={args.srt}:force_style='FontName=Arial,FontSize=22,Outline=2'"
        subprocess.run(
            ["ffmpeg", "-y", "-i", base_path, "-vf", subtitle_filter, "-c:a", "copy", args.output],
            check=True,
        )
        os.remove(base_path)
        print(f"\nتم إنشاء الفيديو بالترجمة: {args.output}")
    else:
        print(f"\nتم إنشاء الفيديو: {base_path}")


if __name__ == "__main__":
    main()
