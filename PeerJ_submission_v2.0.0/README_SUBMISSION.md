# PeerJ 投稿包 · v2.0.0（2026-12-04）

按 PeerJ 官方 Author Instructions（https://peerj.com/about/author-instructions/，2026-12-04 实测）
重组。与 PLOS 版的关键差异：**图与表单独上传、稿件内不嵌任何图或表**；**作者—年份引用**；
**Materials & Methods 在 Results 之前**；**带行号**。

---

## 一、上传清单与槽位对应

| 文件 | PeerJ 上传类型 | 说明 |
|---|---|---|
| `Manuscript.docx` | Manuscript | 首为 Author Cover Page；含 Abstract、正文、声明、References、Figure legends、Supplemental material 清单；**无内嵌图/表**；已开连续行号 |
| `Figure 1.png` … `Figure 5.png` | Figure | 一图一文件，文件名带图号；350 dpi，最短边 1517–1699 px，最长边 ≤3000 px |
| `Table 1.docx` | Table | 独立文件，含表题与脚注 |
| `Table 2.docx` | Table | 35 个 hub，由 `P3_hub_genes.csv` 直接生成（非手抄） |
| `Table 3.docx` | Table | 三个实体：Panel A、Panel B、3b 判定表 |
| `Supplemental Data S1.docx` | Supplemental File | re-docking 验证（正文 Methods 引用为 Data S1） |
| `Supplemental Tables S1-S7.docx` | Supplemental File | 原 Supplementary Tables S1–S7 |
| `Supplemental Article S1.docx` | Supplemental File | STROBE 2007 清单 |

正文与补充材料的交叉引用已统一为 PeerJ 写法（`Table S1`、`Data S1`、`Article S1`），
不再出现 `Supplementary Table` / `Supporting information`。

---

## 二、投稿系统表单字段（直接从本包内容复制）

**Title**
Conserved nerve-injury-associated transcriptional response of the dorsal root ganglion: spinal-cord localisation and an honest repurposing null

**Abstract**
见 `Manuscript.docx` 的 Abstract 段（271 词 / 2,025 字符，限 500 词 / 3,000 字符）。

**Keywords**
chronic postsurgical pain; dorsal root ganglion; spinal cord; transcriptome meta-analysis; drug repurposing; single-cell transcriptomics; spatial transcriptomics; negative results

**Funding Statement**
The author received no financial support for this work. This manuscript reports completed in-silico analyses conducted as preliminary foundation for a pending Fujian Natural Science Foundation grant application; the grant did not fund and did not influence the present analyses, results, or conclusions.

**Competing Interests**
The author declares no financial competing interests. The author has a pending grant application (Fujian Natural Science Foundation) in which ADRA2A is listed among the candidate targets; this application did not fund and did not influence the present analyses, results, or conclusions, and the manuscript was written independently of the grant. ADRA2A is discussed at greater length than the other nine targets because it is the illustrative case for the two-filter rule (full-library AUC 0.532, p = 0.118, fails filter 1; size-independent BH q = 0.0025 passes filter 2 → inconclusive) and because the author's pending grant lists it as a candidate target; this did not affect any analytical choice, and all 10 targets were treated identically in the docking pipeline (Methods; Table 3b).

**Author Contributions**
Y.Y. conceived the study, performed all computational analyses, interpreted the results, and wrote the manuscript.

**Data Availability**
All code, tables and figures are version-controlled in the public GitHub repository at
https://github.com/yyx-4113/cpsp-drg-spinal-repurposing (release v2.0.0; README + CITATION.cff +
MIT LICENSE + reproduction scripts). The 12 primary GEO accessions (GSE267799, GSE212311,
GSE278227, GSE241361, GSE265957, GSE158825, GSE222979, GSE216039, GSE328175, GSE246288,
GSE306403, GSE325938) are public and available from GEO. A Zenodo snapshot of the earlier
reproducibility package is deposited under DOI 10.5281/zenodo.23031998; v2.0.0 adds the
re-docking validation outputs (`P6_redock_validation.csv`/`.json`) and venue-specific
reformatting, while every pre-existing result table and figure is unchanged and byte-identical
to that snapshot. Data are not "available on request".

**Ethics Statement**
见 `Manuscript.docx` 的 Materials & Methods → Ethics statement（二次分析公开去标识化数据；
GSE158825 的 IRB 与知情同意记录在该数据集的原始存档中；动物数据集的 IACUC 由原始存档记录；
本研究未产生新的动物或人体数据）。

---

## 三、PeerJ 格式核对（已实测，非凭记忆）

| 项 | 要求 | 本包状态 |
|---|---|---|
| 稿件格式 | .docx 优先 | ✅ |
| 行号 | 必须有 | ✅ 连续行号（`w:lnNumType`） |
| 页边距 | 1 英寸 | ✅ 2.54 cm |
| 字体 | 12 pt Times | ✅ Times New Roman 12 pt |
| 对齐 | 左对齐 | ✅ |
| 章节顺序 | Abstract → Introduction → Materials & Methods → Results → Discussion → Conclusions → Acknowledgments → References | ✅ |
| 摘要 | ≤500 词 / 3,000 字符，无参考文献 | ✅ 271 词 / 2,025 字符 |
| 图 | 单独文件，文件名含图号，≥300 dpi，900–3000 px | ✅ 5 个文件 |
| 表 | 单独文件，文件名含表号 | ✅ 3 个文件 |
| 补充材料命名 | `Supplemental [Item] S[number]` | ✅ Data S1 / Tables S1-S7 / Article S1 |
| 引用格式 | 作者—年份，文献表按作者字母排序 | ✅ 40 条 |
| Cover letter | 不需要 | — （用 "Notes to Staff" 字段代替） |
| 篇幅附加费 | 排版后 >35 页加收 | **未实测**：本机无 PDF 转换工具，无法得到真实页数。按 15,000 词、12 pt 单栏估算约 30 页上下，接近阈值；投稿系统生成 PDF 后请核对实际页数 |

---

## 四、门禁与可复现

```
python scripts/convert_to_peerj.py     # PLOS 源 → PeerJ 源（引用重写、章节重排、表格拆分）
python scripts/build_peerj_pack.py     # 构建本包
python scripts/peerj_gate.py           # PeerJ 版式门禁（27 项）
python scripts/p7_consistency_gate.py  # 数字/声明一致性（66 项）
python scripts/gate_consistency.py     # 跨文件一致性（57 项）
```

`convert_to_peerj.py` 的两处非机械改动已写入代码注释并留痕：
引用编号→作者年份时，`I²`、`w_i²`、`10⁻¹⁰` 等幂次上标必须保护，否则会被误当成文献 2/4/10；
另有两处原文自带的"叙述式引用+上标"（Yin 2016、Flatters 2008）需丢弃冗余上标而非二次转换。

---

## 五、需要作者决定的一件事

**是否在 "Notes to Staff" 主动说明此前投稿经历。**

事实：本稿曾投 PLOS ONE（稿号 PONE-D-26-48972），未送外审即按 PLOS 出版伦理条款拒稿，
信中明确"不提供具体理由"，两份同行评审意见随信附带（R1 四项全 Yes，R2 两项 Partly/No）。

两种处理：
- **不主动提及**：PeerJ 表单只问"是否正在他刊审理中"，本稿不在审理中，如实答"否"即可，
  不构成虚假陈述。
- **主动一句**：在 Notes to Staff 写一行事实性说明（曾投 PLOS ONE，政策条款拒稿、未给具体理由，
  现按同行评审意见完成修订并改投）。COPE 框架下编辑之间可以互询，主动说明可避免日后被问到时
  显得有所隐瞒；但也会把一个本不存在于 PeerJ 记录中的事件带入本案。

我的建议：**不主动展开叙事，但如被问及则如实回答**，并在投稿前确认稿件自身已无任何可被
追溯的声明-产物不符（本次审计的四项：数据可用性、AI 披露、引用真实性、图像复用，均已逐项实测）。
这一条最终由作者决定，本包不代作选择。
