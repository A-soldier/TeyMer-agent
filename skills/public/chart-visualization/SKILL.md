---
name: chart-visualization
description: 根据数据选择合适的图表类型并生成图表图片
---

# 图表可视化

根据数据特征选择合适图表（折线/柱状/散点/饼图等）并生成图片。

## 流程
1. 明确数据维度与要传达的结论。
2. 用 Python（bash_tool 执行 `python` + matplotlib）生成图表 PNG。
3. 输出到 /mnt/user-data/outputs/ 并 present_file 交付。
