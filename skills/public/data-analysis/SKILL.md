---
name: data-analysis
description: 分析 CSV/Excel 数据（统计、聚合、导出结果）
---

# 数据分析

对上传的 CSV / Excel 数据做统计分析。

## 流程
1. 用 list_uploaded_files_tool 找到上传的数据文件。
2. 用 Python（bash_tool 执行 `python`）读取并分析数据。
3. 计算统计量、分组聚合、找出异常。
4. 把结论写入报告并 present_file 交付。
