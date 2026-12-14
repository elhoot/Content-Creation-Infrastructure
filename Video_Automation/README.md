# المرحلة ٤: المونتاج البرمجي والترجمة وإنتاج الفيديو

هدف المرحلة: تحويل الصور والتعليق الصوتي لملف فيديو نهائي، بترجمة محروقة، بأمر واحد.

## الأدوات

| الأداة | بتعمل إيه | الترخيص | المشروع |
|---|---|---|---|
| FFmpeg | محرك الفيديو الأساسي: قص، دمج، تحويل، ضغط، ترجمة | LGPL-2.1+ / GPL-2.0+ | https://github.com/FFmpeg/FFmpeg |
| MoviePy | مونتاج بالكود (بايثون) للتراكيب الأكثر تعقيدًا | MIT | https://github.com/Zulko/moviepy |
| auto-editor | يقص الصمت والأجزاء الساكنة تلقائيًا | The Unlicense | https://github.com/WyattBlue/auto-editor |
| Shotcut | محرر فيديو بواجهة، مجاني بالكامل | GPL-3.0 | https://github.com/mltframework/shotcut |
| Kdenlive | محرر فيديو احترافي بواجهة | GPL-3.0 | https://github.com/KDE/kdenlive |
| OpenShot | محرر بسيط للمبتدئين | GPL-3.0 | https://github.com/OpenShot/openshot-qt |
| Blender | ثري دي وتحريك ومونتاج | GPL-2.0+ | https://projects.blender.org/blender/blender |
| Manim | رسوم متحركة تعليمية بالكود | MIT | https://github.com/ManimCommunity/manim |
| OpenTimelineIO | تبادل تايم لاين بين البرامج بالكود | Apache-2.0 | https://github.com/AcademySoftwareFoundation/OpenTimelineIO |

## الترجمة (Subtitles)

| الأداة | بتعمل إيه | الترخيص | المشروع |
|---|---|---|---|
| faster-whisper | يطلع SRT بتوقيت من الصوت | MIT | https://github.com/SYSTRAN/faster-whisper |
| stable-ts | تحسين توقيت الترجمة | MIT | https://github.com/jianfch/stable-ts |
| ffsubsync | مزامنة ترجمة جاهزة مع الصوت | MIT | https://github.com/smacke/ffsubsync |
| Argos Translate | ترجمة الترجمة للغة تانية بدون إنترنت | MIT | https://github.com/argosopentech/argos-translate |
| LibreTranslate | خدمة ترجمة مفتوحة تشغّلها بنفسك | AGPL-3.0 | https://github.com/LibreTranslate/LibreTranslate |
| Subtitle Edit | تحرير وتوقيت الترجمة يدويًا | MIT | https://github.com/SubtitleEdit/subtitleedit |

## أوامر جاهزة (FFmpeg)

### ١. تجميع صور + تعليق صوتي في فيديو
```bash
# جهّز قائمة الصور: كل صورة ٥ ثواني
: > images.txt
for f in input/images/*.jpg; do
  echo "file '$PWD/$f'" >> images.txt
  echo "duration 5" >> images.txt
done
echo "file '$PWD/$(ls input/images/*.jpg | tail -1)'" >> images.txt

ffmpeg -y -f concat -safe 0 -i images.txt -i input/narration.wav \
  -vf "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,format=yuv420p" \
  -c:v libx264 -preset veryfast -crf 23 -r 30 -c:a aac -b:a 192k -shortest output/base.mp4
```

### ٢. حرق الترجمة على الفيديو
```bash
ffmpeg -y -i output/base.mp4 \
  -vf "subtitles=output/subtitles.srt:force_style='FontName=Arial,FontSize=22,Outline=2,Shadow=0'" \
  -c:a copy output/final.mp4
```

### ٣. نسخة ريلز ٩:١٦ من نفس الفيديو
```bash
ffmpeg -y -i output/final.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920" -c:a copy output/final-vertical.mp4
```

### ٤. صورة غلاف (ثامبنيل)
```bash
ffmpeg -y -ss 00:00:03 -i output/final.mp4 -frames:v 1 output/thumbnail.jpg
```

### ٥. تسريع الفيديو مع الحفاظ على درجة الصوت
```bash
ffmpeg -y -i output/final.mp4 \
  -filter_complex "[0:v]setpts=PTS/1.15[v];[0:a]atempo=1.15[a]" \
  -map "[v]" -map "[a]" output/fast.mp4
```

### ٦. دمج أكتر من مقطع في ملف واحد
```bash
printf "file '%s'\n" part1.mp4 part2.mp4 part3.mp4 > parts.txt
ffmpeg -y -f concat -safe 0 -i parts.txt -c copy output/joined.mp4
```

### ٧. ضغط الفيديو لحجم أصغر
```bash
ffmpeg -y -i output/final.mp4 -c:v libx264 -preset slow -crf 26 -c:a aac -b:a 128k output/small.mp4
```

## MoviePy: لما تحتاج تحكم أكتر

```bash
pip install "moviepy>=2.0"
python Video_Automation/make_video.py input/images input/narration.wav output/video.mp4 --srt output/subtitles.srt
```

بيبني سلايدشو من الصور، بيركّب الصوت، وبيحرق الترجمة لو موجودة. عدّل في السكريبت لو عايز انتقالات أو نص ثابت.

## ترشيد الموارد في المونتاج

- استخدم `-preset veryfast` و `-crf 23` للتجربة، و`-preset slow -crf 20` للنسخة النهائية مرة واحدة.
- اشتغل على نسخة صغيرة (٧٢٠p) لحد ما تقرر، وبعدها اعمل التصدير النهائي.
- احذف الملفات الوسيطة (`base.mp4`, `images.txt`) بعد ما تخلص.
- أمر واحد بيعمل خطوتين أفضل من أمرين بيعيدوا قراءة نفس الملف.

## بعد ما تخلص

الملف النهائي في `output/final.mp4`، والغلاف في `output/thumbnail.jpg`، والنسخة العمودية في `output/final-vertical.mp4`.
