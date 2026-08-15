---
name: deep-research
description: 多角度网络研究，产出带来源的结构化研究报告
---

# 深度研究

对给定主题做多轮、多角度的网络检索（用 ddg_search_tool 或 tavily_search_tool），
再综合成一份结构化、带来源标注的研究报告。

## 流程
1. 拆解主题为 3-5 个子问题。
2. 对每个子问题独立搜索，保留来源 URL。
3. 交叉验证关键事实，标注不确定项。
4. 写出研究报告（写入 /mnt/user-data/outputs/report.md 并用 present_file 交付）。
