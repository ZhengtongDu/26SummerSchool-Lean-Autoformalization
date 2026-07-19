---
paper_id: P0011
title: "Characterizing Paraphrase-Induced Failures in Lean 4 Autoformalization"
queue_title: "Surface Sensitivity in Lean 4 Autoformalization"
arxiv: "2604.23135v2"
read_with: "read-paper"
date_read: "2026-07-16"
---

# P0011

## 个人评价

这篇论文把“同一个数学命题换一种自然语言说法”变成可测的 paired evaluation。最有价值的结论是：低 surface consistency 主要来自至少一侧 Lean 输出无法编译，而不是两个可编译输出表达了不同数学内容；ProofNet# 的主错误是未知 Mathlib identifier，miniF2F 的主错误是 syntax/elaboration。

## 论文信息

- PDF 标题：*Characterizing Paraphrase-Induced Failures in Lean 4 Autoformalization*
- 作者：William Feng、Ethan Lou、Aryan Sharma
- 版本：arXiv:2604.23135v2，2026-05-17
- PDF：8 页，SHA-256 `65521b7511d8c9daff6500ccf28ae4c62a81c99b7f510a98d0dfdd4a6eef6a44`
- 完整分析：[P0011 analysis](../../../Context/research/literature/paper-capsules/P0011/analysis.md)

## Skill 工作流与实际路径

`prepare_read_paper_workspace.py` 的权威输出为：

- `readpaper_dir`: `/Users/duzhengtong/Documents/mini-sync/Obsidian-Vault/AI4Math-Summer-School/Experiment/literature-audit/readpaper-workspace`
- `markdown_file`: `/Users/duzhengtong/Documents/mini-sync/Obsidian-Vault/AI4Math-Summer-School/Experiment/literature-audit/readpaper-workspace/P0011_skill_read.md`
- `attachments_dir`: `/Users/duzhengtong/Documents/mini-sync/Obsidian-Vault/AI4Math-Summer-School/Experiment/literature-audit/readpaper-workspace/attachments/read-paper-p0011-surface-sensitivity`
- `temp_dir`: `/var/folders/0h/yhprl7xj6jj2gp_287l4tp5w0000gn/T/read-paper-p0011-surface-sensitivity`
- `pdf_file`: `/var/folders/0h/yhprl7xj6jj2gp_287l4tp5w0000gn/T/read-paper-p0011-surface-sensitivity/paper.pdf`
- `text_file`: `/var/folders/0h/yhprl7xj6jj2gp_287l4tp5w0000gn/T/read-paper-p0011-surface-sensitivity/paper.txt`
- `images_dir`: `/var/folders/0h/yhprl7xj6jj2gp_287l4tp5w0000gn/T/read-paper-p0011-surface-sensitivity/images`

PDF 已用 `pdftotext -layout` 实际读取；`extract_pdf_assets.py` 输出 5 个 Figure crop、2 个 embedded 位图、7 个整页渲染、`manifest.json` 和 `markdown_snippets.md`。已目视核验首页/摘要、方法、Figure 1（p.3）、Figure 2（p.4）、Figure 3（p.7）、Tables 1-6 和 Appendix B 的 prompt/wrapper 设置。保留并查看的长期资产为：

![Figure 1](attachments/read-paper-p0011-surface-sensitivity/figures/figure-1-p003.png)

![Figure 2](attachments/read-paper-p0011-surface-sensitivity/figures/figure-2-p004.png)

![Figure 3](attachments/read-paper-p0011-surface-sensitivity/figures/figure-3-p007.png)

## 核心结论

四个 frontier 模型在 ProofNet# 的 surface consistency 为 19.1-49.5%，在 miniF2F 为 44.5-55.5%；compile-both 子集的 GTED median 为 1.0。ProofNet# unknown-identifier 占失败 34-50%，miniF2F syntax/elaboration 合计约 47-70%。BEq+ sound 但 incomplete，因此非等价是保守下界，不是语义证书。

## 未决缺口

匿名代码链接 `https://anonymous.4open.science/r/F232/` 审计返回 HTTP 401；精确规则文件、item manifest、Lean/Mathlib pin、BEq+ patch、raw outputs 和 prompts 均无法验证。需要公开的 source-hashed rule/test release 与专家语义校准集。
