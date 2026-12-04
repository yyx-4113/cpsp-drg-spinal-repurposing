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
| `Supplemental Article S1.pdf` | Supplemental File | STROBE 2007 清单；**PeerJ 明文要求 Supplemental Articles 交 PDF**，故为 PDF 而非 docx |

正文与补充材料的交叉引用已统一为 PeerJ 写法（`Table S1`、`Data S1`、`Article S1`），
不再出现 `Supplementary Table` / `Supporting information`。

> **版本对应关系（如实记录）**：`tag v2.0.0` 早于本次「Supplemental Article S1 由 docx 改 PDF」
> 的打包修正，因此 v2.0.0 树内该文件为 .docx。本修正**只改文件格式与本文档**：6 个 docx 的
> 文本层重建前后 sha256 完全一致（Manuscript.docx 106,843 字符，同一哈希），图片与结果表零改动。
> 已推送到 main，未重打 v2.0.0 tag（重打 tag 会破坏已发布引用的不可变性）。

---

## 二、投稿系统表单字段（直接从本包内容复制）

**Title**
Conserved nerve-injury-associated transcriptional response of the dorsal root ganglion: spinal-cord localisation and an honest repurposing null

**Abstract**
见 `Manuscript.docx` 的 Abstract 段（271 词 / 2,025 字符，限 500 词 / 3,000 字符）。

**Keywords**
dorsal root ganglion; nerve injury; chronic postsurgical pain; neuroinflammation; transcriptome meta-analysis; single-cell and spatial transcriptomics; drug repurposing; negative results

（备选第 9 个：`spinal cord`。若标题保留 spinal-cord localisation，或不改短标题，建议加上；改成短标题后靠这个词保住该发现的检索入口。**刻意不加 `neuropathic pain`**：全文口径是 nerve-injury-associated，SNI 只是模型之一，用该词等于把模型当疾病，正是上一轮被挑的口径问题。）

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

**Notes to Reviewers（邀请审稿人的说明，会原文进邀请邮件）**

> This is a reanalysis of 12 public transcriptomes that asks a question most pain-transcriptome
> papers skip: does a DRG-centred nerve-injury programme replicate across species and models, and
> does it survive an honest attempt at target ranking?
>
> Three things may be of specific interest. First, the meta-analysis spans rat, mouse and human,
> keeps incision and nerve injury as separate arms, and uses the incision contrast as a held-out,
> non-circular translation test rather than pooling it. Second, hub identification is dual machine
> learning with leave-one-dataset-out validation, not differential-expression ranking. Third, the
> drug-repurposing arm reports a null and then dissects it: full-library docking gives AUC 0.532
> (p = 0.118), whereas the 620-drug CNS-prior subset gives 0.618, a breadth flip that shows how
> subsetting manufactures apparent enrichment. Cognate-ligand re-docking bounds that null, and the
> controls indicate the limit lies in scoring saccharides and polyphosphates rather than in sampling
> depth.
>
> All code and every result table are version-controlled under a tagged public release, so any
> reported number can be checked directly.

166 词 / 1,154 字符。**短版（若字段限长）**：A 12-dataset cross-species meta-analysis of the
dorsal root ganglion that separates incision from nerve injury, uses incision as a held-out
translation test, calls hubs by dual machine learning with leave-one-dataset-out validation, and
reports a drug-repurposing null together with a dissection of it: full-library AUC 0.532
(p = 0.118) versus 0.618 in a CNS-prior subset, a breadth flip showing how subsetting manufactures
enrichment. Code and all tables are in a tagged public release.（72 词 / 488 字符）

写这段的三条纪律：①不出现 "first time / novel / groundbreaking"——PeerJ 明说不以新颖性审稿，
写了反而显得不懂规则；②阴性结论**不放在第一句**，先用可核查的方法学问题钓住审稿人，否则容易被
"没新意"直接拒审；③三个"具体"全部带数字（0.532 / 0.618 / 620），因为这段的功能是让人相信
点开 PDF 能查到东西，而不是听形容词。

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
| 补充材料命名 | `Supplemental [Item] S[number]` | ⚠️ Data S1 / Article S1 合规；`Supplemental Tables S1-S7.docx` 为**已接受的偏差**（源实为 8 张表，含 S5b，合并一文件便于阅读；若编辑要求拆分再拆） |
| 补充材料格式 | 图 PDF/JPG/EPS/PNG；表 PDF/DOCX/XLSX；**Article 必须 PDF** | ✅ Data S1=docx、Tables S1-S7=docx、Article S1=pdf |
| 引用格式 | 作者—年份，文献表按作者字母排序 | ✅ 40 条 |
| Cover letter | 不需要 | — （用 "Notes to Staff" 字段代替） |
| 费用 | 固定 APC + **长篇附加费** | APC **$2,370 + 当地税**（定价页 2026-12-01 更新，可选加项仅「非商业许可 $395」「按字数计价的语言润色」）。**另有**：Author Instructions 明文——最终**排版后 PDF 超过 35 页**需另付服务费（非 APC，且不可用折扣码），须先邮件 `editorial.support@peerj.com` 商议。本稿正文 13,139 词 + 文献 2,891 词，按 500–600 词/页估算约 **25–31 页**（含 5 图 3 表），**低于阈值但余量不大**，须在系统生成 PDF 后核对真实页数 |

---

## 四、门禁与可复现

```
python scripts/convert_to_peerj.py     # PLOS 源 → PeerJ 源（引用重写、章节重排、表格拆分）
python scripts/build_peerj_pack.py     # 构建本包（含 STROBE → PDF）
python scripts/peerj_gate.py           # PeerJ 版式门禁（27 项）
python scripts/p7_consistency_gate.py  # 数字/声明一致性（66 项）
python scripts/gate_consistency.py     # 跨文件一致性（57 项）
python scripts/peerj_presubmit_audit.py  # 投稿前合规体检（27 项：纸张/页边距/字体/对齐/
                                         # 表格单页适应/图像像素边界/补充材料格式与体积）
```

当前状态（2026-12-04 复核）：peerj_gate 27/27、p7 66/0、consistency 57/0、
presubmit_audit **FAIL=0 / WARN=1**（WARN 即上表所述 Tables S1-S7 合并命名）。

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
- **第三条路（本次核实官方政策时新发现，供参考）**：PeerJ 有明文 **"Prior Peer Review
  Consideration"** 政策——愿意采用其他期刊已完成的同行评审，以缩短决定时间。走这条路需：
  ①**取得原刊书面许可**（官方原文 "Please obtain written permission from the other journal
  to use these reviews and upload it as a Supplemental File"），作为 Supplemental File 上传；
  ②在 Notes to Staff 说明；③上传 "external reviews" 类型的评审文件；④另交一份"据评审所作修改"
  的说明文档。**且 PeerJ 员工会自行联系原刊**确认评审"complete and unedited"并索取许可
  （"Staff will then contact the other journal…"），故这条路上没有绕开许可的写法。
  本稿手上的 PLOS R1/R2 报告正好可用，但**必须先向 PLOS 申请书面许可**，且等于主动披露投稿史。
  该路径收益是可能直接进入修回而非再送审，成本是披露 + 等待对方答复（对方亦可能拒绝）。

我的建议：**不主动展开叙事，但如被问及则如实回答**，并在投稿前确认稿件自身已无任何可被
追溯的声明-产物不符（本次审计的四项：数据可用性、AI 披露、引用真实性、图像复用，均已逐项实测）。
这一条最终由作者决定，本包不代作选择。

---

## 六、投稿入口与操作顺序（2026-12-04 实测）

**入口**：<https://peerj.com/new> —— 实测 2026-12-04 12:55 (GMT+8) 打开即**跳转至
<https://peerj.com/login>**，即必须先登录才进入投稿向导。另一条同址路径：期刊主页
<https://peerj.com/journals/peerj> 的 "Submit article" / "Submit now" 按钮同样指向 `peerj.com/new`。
投稿系统是 PeerJ 自建系统，**不是 Editorial Manager / ScholarOne**，无需另找出版社投稿平台。

**登录**：用已有 PeerJ 账号；若无则在同一登录页注册。建议注册/登录邮箱与稿件 cover page 一致
（960856791@qq.com），并在账号里绑定 ORCID `0009-0004-9698-6552`。

**流程里还有三项要现场准备（非文件类）**：
1. **Subject areas**：从 PeerJ 自带的学科分类里勾选。这一项决定稿件被派给哪位 Academic Editor，
   对命运的影响**大于关键词**，需在表单里看清标签再选（本文件不列标签名——我不会凭记忆报 PeerJ 的
   分类表，那正是"未核实就填数字"的同一类错误）。
2. **推荐 Academic Editors**：据投稿经验帖至少 2 名（官方指南未载明数量，以表单为准）。
3. **推荐审稿人**：同帖称至少 2 名（同上，以表单为准）。这两位应是能读懂 bulk meta + 分子对接的人，
   建议一为疼痛/DRG 神经生物学方向、一为计算/生物信息方向，避开近 5 年合作者。

**上传顺序（一个文件一个槽位，共 12 个文件）**：

| 序 | 文件 | 槽位 |
|---|---|---|
| 1 | `Manuscript.docx` | Manuscript |
| 2–6 | `Figure 1.png` … `Figure 5.png` | Figure ×5（一图一文件，**勿合并**） |
| 7–9 | `Table 1.docx`、`Table 2.docx`、`Table 3.docx` | Table ×3 |
| 10 | `Supplemental Data S1.docx` | Supplemental file（标签 Data S1） |
| 11 | `Supplemental Tables S1-S7.docx` | Supplemental file（标签 Tables S1-S7） |
| 12 | `Supplemental Article S1.pdf` | Supplemental file（标签 Article S1） |

**表单字段**：Title / Abstract / Keywords / Funding / Competing Interests /
Author Contributions / Data Availability 全部见本文件第二节，直接复制。

**提交前最后三件事**：
1. 确认系统生成的 PDF 里行号连续、图注位置正确、表格未挤成乱码（系统会重排，务必看一眼），
   **并记下末页页码**——若超过 35 页，需先邮件 `editorial.support@peerj.com` 商议长篇附加费，否则可能在录用后被动加收；
2. 确认"是否正在其他期刊审理"如实答 **否**（本稿当前不在任何刊审理中）；
3. Notes to Staff 按第五节的决定填写或不填。
