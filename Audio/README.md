# المرحلة ٢: الصوت (تعليق صوتي، تحسين، تفريغ)

هدف المرحلة: تطلع من السكريبت بملف صوت نضيف، وترجمة مبدئية بوقتها لو محتاجها.

## أدوات التعليق الصوتي (TTS)

| الأداة | بتعمل إيه | الترخيص | المشروع |
|---|---|---|---|
| Piper | تعليق صوتي محلي سريع وخفيف، فيه أصوات عربية | MIT | https://github.com/rhasspy/piper |
| Kokoro | جودة عالية للصوت الإنجليزي | Apache-2.0 | https://github.com/hexgrad/kokoro |
| MeloTTS | أصوات بعدة لغات | MIT | https://github.com/myshell-ai/MeloTTS |

> أدوات استنساخ الصوت (زي XTTS) موجودة، لكن موديلاتها بترخيص بيقيّد الاستخدام التجاري، فمش مدرجة هنا. لو احتجتها راجع ترخيص الموديل الأول.

### Piper: أسرع وأخف اختيار

```bash
pip install piper-tts

# نزّل صوت من مكتبة الأصوات: https://huggingface.co/rhasspy/piper-voices
# ملفين: <voice>.onnx و <voice>.onnx.json

piper --model ar_JO-kareem-medium.onnx --output_file narration.wav < input/script.txt
```

ملاحظات:
- خلّي الملف النصي نص صافي بدون علامات مارك داون، الصوت بيقراها حرفيًا.
- اقسم النص لجزئين لو طويل، ودمجهم بعدين بأمر FFmpeg واحد.
- الصوت الافتراضي بيطلع بمعدل 22050 هرتز. لو محتاج جودة أعلى استخدم `--output_file` بمعدل أعلى في أمر التحويل بعد كده.

## تحسين الصوت وتنقيته

| الأداة | بتعمل إيه | الترخيص | المشروع |
|---|---|---|---|
| FFmpeg | تنقية، تسوية مستوى الصوت، إزالة صمت، تحويل الصيغ | LGPL-2.1+ / GPL-2.0+ | https://github.com/FFmpeg/FFmpeg |
| DeepFilterNet | إزالة ضوضاء الخلفية من تسجيل حقيقي | MIT / Apache-2.0 | https://github.com/Rikorose/DeepFilterNet |
| Demucs | فصل الكلام عن الموسيقى أو الضوضاء | MIT | https://github.com/facebookresearch/demucs |
| Audacity | تحرير صوت يدوي بواجهة بسيطة | GPL-2.0+ | https://github.com/audacity/audacity |
| Pedalboard | مؤثرات صوت بالكود | GPL-3.0 | https://github.com/spotify/pedalboard |

```bash
# تسوية مستوى الصوت (نفس المستوى في كل فيديو)
ffmpeg -i raw.wav -af "loudnorm=I=-16:TP=-1.5:LRA=11" narration.wav

# إزالة ضوضاء خفيفة
ffmpeg -i raw.wav -af "afftdn=nf=-25" clean.wav

# قص الصمت من أول الملف وآخره
ffmpeg -i raw.wav -af "silenceremove=start_periods=1:start_silence=0.2:start_threshold=-45dB:areverse,silenceremove=start_periods=1:start_silence=0.2:start_threshold=-45dB:areverse" trimmed.wav

# تجهيز أي فيديو للتفريغ: صوت أحادي 16 كيلوهرتز
ffmpeg -i video.mp4 -vn -ac 1 -ar 16000 audio_for_whisper.wav
```

**قاعدة موارد:** نضّف الصوت مرة واحدة واحفظ الناتج. كل أمر بيشتغل على الملف الأصلي من الأول = وقت ضايع.

## تفريغ الصوت لنص (Transcription)

| الأداة | بتعمل إيه | الترخيص | المشروع |
|---|---|---|---|
| faster-whisper | تفريغ سريع على المعالج، بيطلع توقيت لكل جملة | MIT | https://github.com/SYSTRAN/faster-whisper |
| whisper.cpp | نفس الفكرة بلغة C، بيشتغل على أجهزة ضعيفة | MIT | https://github.com/ggml-org/whisper.cpp |
| stable-ts | تحسين توقيت الترجمة | MIT | https://github.com/jianfch/stable-ts |
| ffsubsync | مزامنة ترجمة موجودة مع الصوت | MIT | https://github.com/smacke/ffsubsync |

### استخدام السكريبت الجاهز

```bash
pip install faster-whisper
python Audio/transcribe.py input/narration.wav --language ar --model small --out output/subtitles.srt
```

بيطلعلك ملفين:
- `subtitles.srt` — الترجمة بتوقيتها، جاهزة للحرق على الفيديو.
- `subtitles.txt` — النص لوحده.

**ترشيد الموارد:** ابدأ بموديل `small` على المعالج. لو النتيجة مش دقيقة كفاية جرّب `medium` مرة واحدة بس. موديل `large` محتاج كارت شاشة ومش بيستاهل في فيديو عادي.

## بعد ما تخلص

- `narration.wav` → بيروح لـ `Video_Automation/` كمسار صوت الفيديو.
- `subtitles.srt` → بيتحرق على الفيديو في نفس المرحلة.
