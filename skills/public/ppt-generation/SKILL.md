---
name: ppt-generation
description: 把内容生成文字排版的 PPT/PPTX 幻灯片（封面 + 内容页 + 要点）
---

# PPT 生成（文字式）

把给定内容整理成结构清晰的 PPT/PPTX 幻灯片。

## 流程

### 1. 制定计划

在 `/mnt/user-data/workspace/` 下创建一个 JSON 计划文件（如 `plan.json`）：

```json
{
  "title": "演示标题",
  "slides": [
    {"slide_number": 1, "type": "title", "title": "主标题", "subtitle": "副标题"},
    {"slide_number": 2, "type": "content", "title": "章节标题", "key_points": ["要点 1", "要点 2", "要点 3"]},
    {"slide_number": 3, "type": "content", "title": "总结", "key_points": ["结论 A", "结论 B"]}
  ]
}
```

- 第一页 `type` 用 `title`（含 `subtitle`），其余用 `content`（含 `key_points`）。
- 要点要精炼，每条一行，别太长。

### 2. 执行生成

用 write_file_tool 写好 plan.json 后，用 bash 执行：

```bash
python /mnt/skills/public/ppt-generation/scripts/generate.py \
  --plan-file /mnt/user-data/workspace/plan.json \
  --output-file /mnt/user-data/outputs/presentation.pptx
```

### 3. 交付

用 present_file 交付 `/mnt/user-data/outputs/presentation.pptx`。

## 注意

- 不要自己去读 generate.py 的源码，直接按上面参数调用即可。
- 本技能生成的是文字排版 PPT（无配图）；如需配图需另行接入图像生成。
