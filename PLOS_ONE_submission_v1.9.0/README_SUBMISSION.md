# PLOS ONE 投稿包 · v1.9.0（2026-12-04 更新）

> 本文件夹为**投往 PLOS ONE 的最终上传文件集合**。所有稿件已通过四级一致性闸门（见末尾）。
> 与 `submission_pack/` 中的 Scientific Reports 旧清单（SUBMISSION_MANIFEST.md / Reporting_Summary.md）**无关、请勿混用**——那两份已标注 SUPERSEDED，不投 PLOS ONE。

---

## 0. 投稿网址（Editorial Manager）

**PLOS ONE 投稿系统（Editorial Manager）：**
👉 **https://www.editorialmanager.com/pone**

（期刊代码 `pone`；通讯作者须在 EM 个人资料填 ORCID iD 0009-0004-9698-6552。最终 "Submit" 需你本人 EM 凭据点击，agent 不登期刊系统。）

---

## 1. 本文件夹文件 → EM 上传类型对照

| 文件 | EM 上传类型 | 说明 |
|---|---|---|
| `Manuscript.docx` | **Manuscript** | 主稿：标题页 → Author Summary → 摘要（≤300 词）→ 引言 → 结果 → 讨论 → 方法 → 参考文献 → 利益声明/数据可用性/AI 披露 → 表 1–3（内嵌）→ 图注（内嵌）→ Supporting information 图注（已补在文末）。Times New Roman 12 pt，双倍行距。 |
| `Cover_Letter.docx` | **Cover Letter** | 投稿信（≤1 页）。含贡献概述、与已发表工作关系、文章类型（Article）、建议学术编辑、反对审稿人。未请求 APC 减免。 |
| `Fig1_geneset_programme.png` | **Figure 1** | 350 DPI |
| `Fig2_hub_convergence.png` | **Figure 2** | 350 DPI |
| `Fig3_DRG_neuron_subtype_localisation.png` | **Figure 3** | 350 DPI |
| `Fig4_spinal_lineage_visium.png` | **Figure 4** | 350 DPI |
| `Fig5_docking_honest_null.png` | **Figure 5** | 350 DPI |
| `Supporting_Information.docx` | **Supplementary Information** | S1–S7（含 S5b），每个 SI 项均带 S 编号、<20 MB。图注已列于主稿文末。 |
| `Human_Participants_Research_Checklist.docx` | **Other** | ⚠️ **PLOS 技术检查退回要求补件（稿件号 PONE-D-26-48972）**。本稿含人类数据集 GSE158825，须作为 "Other" 文件上传。已按 2026 版清单三条据实填写（Q1 未自获伦理批准→说明原始 GEO 沉积已含 IRB/知情同意；Q2 无前瞻性招募→N/A；Q3 回顾性档案数据→已填数据获取日期 2026-09 与"未接触可识别信息"，引用主稿 Methods L180）。 |
| `STROBE_Checklist.docx` | **Supporting Information / 可选** | ⚠️ 见第 3 节「STROBE 适用性」说明，确认后再决定是否上传。 |

> PLOS ONE 要求：**图必须作为单独文件上传，不得仅嵌在主稿**（本包图件已单独提供，主稿内嵌版仅供审稿预览）；**表必须内嵌主稿**（本包表 1–3 已内嵌）；**SI 图注须列于主稿末尾**（已在 `Manuscript.docx` 文末补 "Supporting information" 段）。

---

## 2. 投稿前必核（声明与元数据，务必照填）

- **作者**：Yang Y（单作者），**无任何学位后缀**（仅医学学士 B.M.，EM 中勿填 MD/PhD/MS）。ORCID 0009-0004-9698-6552。
- **单位**：The Second Affiliated Hospital of Fujian University of Traditional Chinese Medicine, Fuzhou, Fujian 350003, China.
- **文章类型**：Article（original research）。
- **Author Summary**：主稿已含（PLOS ONE 强制）。
- **数据可用性**：主稿 Data Availability 已回填 **Zenodo concept DOI 10.5281/zenodo.23031998**（可复现包 record 23031999，已发表；归档快照与 v1.9.0 的结果表/图逐字节一致，仅稿件措辞与两处参数标签不同；非 "available on request"）。
- **基金/课题号**：**无**。本稿为福建省自然科学基金（FJNSF）在申项目的"前期研究基础"，无课题号；利益声明按此措辞填写（ADRA2A 列为候选靶但并未资助/影响本研究）。
- **AI 使用披露**：主稿 Methods 已含；EM 若有 AI 申报项须勾选并保持一致。
- **伦理**：再分析公共 GEO 数据，未产生新人体/动物数据；原研究 IRB/IACUC 已获批，本分析无需额外审批（主稿 Methods "Ethics oversight" 已述）。
- **阴性/诚实成果**：ADRA2A 全库 AUC 0.532 (p=0.118 NS) 为诚实阴性；勿在 EM highlights 中宣称"重定位命中"。

---

## 3. STROBE 适用性说明（重要）

`STROBE_Checklist.docx` 是按"观察性研究再分析"框架填写的 STROBE 2007 清单。**本稿实为对公共转录组的纯计算再分析，并非严格意义的观察性流行病学研究**；PLOS ONE 仅对观察性研究强制 STROBE。

- 若 EM 在投稿流程中未要求报告指南清单 → **可不传 STROBE**，避免误导编辑。
- 若你希望主动附上以显严谨 → 可作为 Supporting Information 上传（文件名已带 S 编号习惯，但本文件名为 `STROBE_Checklist.docx`，上传时 EM 类型选 Supporting Information 即可）。
- 建议：先不传，待技术检查或编辑要求时再补。

---

## 4. 一致性闸门状态（上传前已全绿）

| 闸门 | 结果 |
|---|---|
| `p7_consistency_gate.py`（权威，27 项关键数重算对账） | **0 failure / 0 warning / 70 passed** |
| `gate_consistency.py` | 57 PASS / 0 FAIL |
| `verify_sr_docx.py`（5 图内嵌 350 DPI） | 47 PASS / 0 FAIL |
| `gate_word.py`（标题 16 词、摘要 261 词、40 refs、8 显示项） | ALL PASS |

本次整理仅在主稿文末补 "Supporting information" 图注段（S1–S7 标题），**未改动任何数字、基因符号、p 值、引用**；重建 docx 后四级闸门复跑仍全绿，数值零漂移。

---

## 5. 上传步骤（EM 内）

1. 登 EM（pone）→ Start new submission → Article type = **Article**。
2. 填标题（16 词）、摘要（非结构化 ≤300 词）、作者/单位/ORCID（见 §2）。
3. 传 `Manuscript.docx` → *Manuscript*。
4. 传 `Fig1`–`Fig5`（5 个 PNG，350 DPI）→ 各自 *Figure* 项。
5. 传 `Supporting_Information.docx` → *Supplementary Information*。
6. 传 `Cover_Letter.docx` → *Cover Letter*。
7. 声明步骤：确认作者贡献、数据可用性（Zenodo DOI）、利益声明（在申基金措辞）、AI 使用披露。
8. （必传·补件）传 `Human_Participants_Research_Checklist.docx` → **Other**（PLOS 退回要求，见 §1 行说明）。
9. （可选）传 `STROBE_Checklist.docx` → *Supplementary Information*（见 §3）。
10. 预览 EM 生成的 PDF 校样：确认 Methods 在末、表 1–3 在、图注在、无 `[truncated]`/中文/占位符。
11. **Submit**（需你本人凭据）。

---

*版本 v1.9.0；可复现包 Zenodo record 23031999（concept DOI 10.5281/zenodo.23031998）。源稿件 `reports/MVP_PLOSONE_submission.md` 经 `scripts/build_sr_submission_pack.py` 重建为 `Manuscript.docx`。*
*2026-10-01 更新（PLOS 技术检查退回 PONE-D-26-48972）：① 主稿 Methods 伦理段补"数据于 2026-09 从 NCBI GEO 获取 + 作者未接触可识别个体信息"两句（仅文本，无数字改动）；② 重建 docx，四级闸门复跑仍全绿；③ 新增填写好的 `Human_Participants_Research_Checklist.docx`（按 2026 版三条作答），作为 EM "Other" 文件上传。*
*2026-12-04 更新（v1.9.0）：① 摘要/Author Summary 的 I² 归属改正为 core 48.0%／全基因 41.8%；② Results 的 LASSO 惩罚标注由 λ.1se 改为 λ.min（与 Methods 及 `p3_ml.py` 一致）；③ Fig. 4 图注补 GSE328175 细胞数；④ 投稿信删"预注册"表述、首段 CPSP 改 nerve-injury 口径。四项均未改动任何结果数字。*
