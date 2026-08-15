---
name: image-generation
description: 从结构化提示词生成图片
---

# 图片生成

从结构化提示词生成图片。

## 流程
1. 把需求转化为详细的图像提示词（主体、风格、构图、光线）。
2. 调用可用的图像生成能力（如 OpenAI 图像 API 或其它 provider）。
3. 把生成的图片保存到 /mnt/user-data/outputs/ 并 present_file 交付。
