# المرحلة ٣: الصور والمرئيات

هدف المرحلة: تطلع بصور لكل مشهد في السكريبت، بخلفية نظيفة ومقاس واحد، جاهزة للمونتاج.

## أدوات توليد الصور

| الأداة | بتعمل إيه | الترخيص | المشروع |
|---|---|---|---|
| ComfyUI | واجهة تشغيل موديلات الصور المفتوحة بمخطط مرئي، أخف من الواجهات التانية على أجهزة ضعيفة | GPL-3.0 | https://github.com/comfyanonymous/ComfyUI |
| Stable Diffusion WebUI | واجهة شاملة لتوليد الصور وتعديلها | AGPL-3.0 | https://github.com/AUTOMATIC1111/stable-diffusion-webui |
| diffusers | مكتبة بايثون لتشغيل الموديلات بالكود مباشرة | Apache-2.0 | https://github.com/huggingface/diffusers |

### ComfyUI (الأسهل للبداية)

```bash
git clone https://github.com/comfyanonymous/ComfyUI
cd ComfyUI
pip install -r requirements.txt
python main.py
# افتح http://127.0.0.1:8188
```

الموديلات بتتحط في `ComfyUI/models/checkpoints`. الموديلات المفتوحة موجودة على
https://huggingface.co/models — راجع ترخيص كل موديل قبل الاستخدام التجاري.

**ترشيد الموارد:**
- ولّد الصور بمقاس صغير الأول (مثل ٥١٢×٥١٢) لحد ما تعجبك، وبعدها كبّر.
- اقفل البرنامج بعد ما تخلص. الموديل بيفضل محمّل في الذاكرة وبيستهلك الجهاز.
- ولّد كل صور الحلقة في جلسة واحدة بدل ما تفتح وتقفل لكل صورة.

### diffusers: توليد صورة بأمر واحد

```python
# pip install diffusers torch accelerate
from diffusers import AutoPipelineForText2Image
import torch

pipe = AutoPipelineForText2Image.from_pretrained(
    "stabilityai/sd-turbo", torch_dtype=torch.float16, variant="fp16"
).to("cuda")  # على المعالج: شيل .to("cuda") واستخدم torch.float32

image = pipe(prompt="a calm desk with a laptop, soft window light", num_inference_steps=4).images[0]
image.save("output/scene-01.png")
```

## إزالة الخلفيات وتنقية الصور

| الأداة | بتعمل إيه | الترخيص | المشروع |
|---|---|---|---|
| rembg | إزالة خلفية الصورة بأمر واحد | MIT | https://github.com/danielgatis/rembg |
| IOPaint | مسح أي عنصر من الصورة (inpainting) | Apache-2.0 | https://github.com/Sanster/IOPaint |
| Pillow | قص، تحجيم، تحويل صيغ، إضافة تدرّج لوني | MIT-CMU | https://github.com/python-pillow/Pillow |
| OpenCV | معالجة صور برمجية | Apache-2.0 | https://github.com/opencv/opencv |
| ImageMagick | أوامر سريعة لمعالجة مجموعة صور | ImageMagick License | https://github.com/ImageMagick/ImageMagick |
| GIMP | تحرير يدوي كامل | GPL-3.0 | https://www.gimp.org |
| Krita | رسم وتحرير لوحات | GPL-3.0 | https://krita.org |

```bash
# إزالة الخلفية
pip install "rembg[cpu]"
rembg i input/scene-01.jpg output/scene-01.png

# كل صور مجلد مرة واحدة (بدل ما تكرر الأمر)
for f in input/*.jpg; do rembg i "$f" "output/$(basename "${f%.jpg}").png"; done

# توحيد المقاس لكل الصور: 1080×1920 مع خلفية سوداء
for f in output/*.png; do
  ffmpeg -y -i "$f" -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=black" "${f%.png}-9x16.png"
done
```

## قواعد بصرية تخلي الحلقة شكلها واحد

1. **مقاس واحد لكل الصور.** اختار 1080×1920 للريلز أو 1920×1080 لليوتيوب والتزم.
2. **وصف واحد متكرر** في كل الصور (نفس الأسلوب: "flat illustration, warm colors") عشان الشكل يبقى متناسق.
3. **مساحة للنص.** سيبلك مساحة فاضية فوق أو تحت لو هتحط كلام على الصورة.
4. **الاحترام والحقوق.** متولّدش صورة لشخص حقيقي أو علامة تجارية مش من حقك، ومتستخدمش صور مش ليك.

## بعد ما تخلص

حط الصور في `input/images` وسمّيها بالترتيب: `img001.jpg`, `img002.jpg`, ... عشان أمر تجميع الفيديو يقراها بالترتيب الصح.
