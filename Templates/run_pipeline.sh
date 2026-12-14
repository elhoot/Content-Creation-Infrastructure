#!/usr/bin/env bash
# مسار تشغيل كامل: صور + تعليق صوتي -> فيديو نهائي بترجمة.
#
# الاستخدام:
#   bash Templates/run_pipeline.sh Templates/episode.yaml
#
# محتاج على الجهاز: ffmpeg + python3 (ومكتبة faster-whisper لو الترجمة مطلوبة).

set -euo pipefail

CONFIG="${1:-Templates/episode.yaml}"

if [ ! -f "$CONFIG" ]; then
  echo "ملف الإعدادات مش موجود: $CONFIG"
  exit 1
fi

# قارئ بسيط لملف yaml: بياخد قيمة المفتاح من أول سطر مطابق
get() {
  grep -E "^$1:" "$CONFIG" | head -1 | sed -E 's/^[^:]+:[[:space:]]*//; s/^"//; s/"$//'
}

PROJECT="$(get project_name)"
NARRATION="$(get narration)"
IMAGES_DIR="$(get images_dir)"
SECONDS_PER_IMAGE="$(get seconds_per_image)"
RESOLUTION="$(get resolution)"
FPS="$(get fps)"
MAKE_SUBS="$(get make_subtitles)"
LANGUAGE="$(get language)"
WHISPER_MODEL="$(get whisper_model)"
OUT_DIR="$(get output_dir)"

WIDTH="${RESOLUTION%x*}"
HEIGHT="${RESOLUTION#*x}"

echo "== $PROJECT =="
echo "الصوت: $NARRATION"
echo "الصور: $IMAGES_DIR"

if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "محتاج تنزّل FFmpeg الأول (شوف README.md)."
  exit 1
fi
if [ ! -f "$NARRATION" ]; then
  echo "ملف الصوت مش موجود: $NARRATION"
  exit 1
fi
if ! ls "$IMAGES_DIR"/*.jpg >/dev/null 2>&1 && ! ls "$IMAGES_DIR"/*.png >/dev/null 2>&1; then
  echo "مفيش صور في: $IMAGES_DIR"
  exit 1
fi

mkdir -p "$OUT_DIR"

# ---------- الخطوة ١: الترجمة (اختيارية) ----------
SRT="$OUT_DIR/subtitles.srt"
if [ "$MAKE_SUBS" = "yes" ]; then
  echo "-- تفريغ الصوت لترجمة"
  if python3 Audio/transcribe.py "$NARRATION" --language "$LANGUAGE" --model "$WHISPER_MODEL" --out "$SRT"; then
    echo "   تم: $SRT"
  else
    echo "   تعذّر التفريغ، هنكمل بدون ترجمة"
    rm -f "$SRT"
  fi
fi

# ---------- الخطوة ٢: قائمة الصور بمددها ----------
LIST="$OUT_DIR/images.txt"
: > "$LIST"
FIRST=""
LAST=""
for f in "$IMAGES_DIR"/*.jpg "$IMAGES_DIR"/*.jpeg "$IMAGES_DIR"/*.png; do
  [ -f "$f" ] || continue
  if [ -z "$FIRST" ]; then FIRST="$f"; fi
  LAST="$f"
  printf "file '%s'\nduration %s\n" "$PWD/$f" "$SECONDS_PER_IMAGE" >> "$LIST"
done
# آخر صورة لازم تتكرر مرة أخيرة عشان أمر الدمج يقراها
printf "file '%s'\n" "$PWD/$LAST" >> "$LIST"

# ---------- الخطوة ٣: تجميع الصور + الصوت ----------
echo "-- تجميع الفيديو"
BASE="$OUT_DIR/base.mp4"
ffmpeg -y -f concat -safe 0 -i "$LIST" -i "$NARRATION" \
  -vf "scale=${WIDTH}:${HEIGHT}:force_original_aspect_ratio=decrease,pad=${WIDTH}:${HEIGHT}:(ow-iw)/2:(oh-ih)/2,format=yuv420p" \
  -c:v libx264 -preset veryfast -crf 23 -r "$FPS" \
  -c:a aac -b:a 192k -shortest "$BASE"

# ---------- الخطوة ٤: حرق الترجمة ----------
FINAL="$OUT_DIR/final.mp4"
if [ -f "$SRT" ]; then
  echo "-- حرق الترجمة"
  ffmpeg -y -i "$BASE" \
    -vf "subtitles=${SRT}:force_style='FontName=Arial,FontSize=22,Outline=2'" \
    -c:a copy "$FINAL"
  rm -f "$BASE"
else
  mv "$BASE" "$FINAL"
fi

rm -f "$LIST"

echo ""
echo "خلصنا. الفيديو: $FINAL"
