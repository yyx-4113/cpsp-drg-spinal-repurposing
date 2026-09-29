# MVP 论文 SCI 期刊推荐（联网核实版 · 第三版 / 2026-09-30）

- **核实日期**：2026-09-29 ~ 2026-09-30（第三版，覆盖 2026-09-26 第二版）
- **JIF 来源年份**：2024 数据年（Clarivate JCR 2025 发布；PLOS ONE 另含 2025 数据年 2.8 一并标注）。**所有 IF / 分区均经本轮联网二次核实**，非凭记忆。
- **纪律声明**：所列期刊均经核实为 **SCIE（Web of Science / JCR）收录**；**CiteScore（Scopus）≠ 影响因子（JCR/Web of Science）**，已严格区分。职称/结题填报时请以投稿当下官方 JCR 为准。
- **论文画像**（决定推荐）：纯计算（多数据集 Stouffer meta + 双 ML + 对接/全库重定位），主线 = 神经免疫/OXPHOS 轴（非离子通道），诚实阴性重定位（ADRA2A 全库 AUC 0.532, p=0.118 NS）。证据层级 = **方法学严谨 + AXIS 整合 + 透明阴性**（非"新基因发现"型发现稿）。
- **PLOS ONE 已锁定为 pivot**（SCIE, IF 2.8, Q2，明确接收阴性/null 结果，投稿包已就绪、Zenodo 可复现包已发表于 record 23031999）。本版据此重排并**纠正第二版若干高估/失准的 IF**，且**剔除已被用户拉黑的 PeerJ**。

---

## 〇、证据层级闸门（决定推荐边界，务必遵守）

本稿核心贡献是「方法学严谨 + AXIS 整合 + 诚实阴性」的组合，**不新颖的是单个 hub 基因与神经免疫/OXPHOS 机制本身**。据此：

- ✅ **首推 = 对纯再分析 / 阴性结果友好、重方法严谨的期刊**：PLOS ONE（已锁）、BMC Bioinformatics、BMC Medical Genomics、Frontiers in Medicine。
- ⚠️ **高 IF 但证据闸门友好档**（同证据层级、可冲更高 IF）：Journal of Translational Medicine（7.5）、Frontiers in Immunology（5.9）——主题契合、不嫌弃 reanalysis。
- ⛔ **不得把高 IF 发现型刊当首推**（JNI 10.1 / BBA 类要求明确、新颖、机制或转化过硬实证）；JNI 仅作「补出 Stretch 正面证据（Visium/MD/人源 qPCR）后的冲刺档」。
- ⛔ **PeerJ 系列（含 PeerJ / PeerJ Computer Science）：2026-09-28 用户明确拉黑，今后一律不再推荐**（投稿系统繁琐）。本版已剔除。
- ⚠️ *Scientific Reports* 已编辑拒稿，不再首推。

---

## 一、首选（已锁 pivot，现实可达 + 契合）

| 期刊 | SCIE | 2024 JIF | JCR | 中科院 | OA/APC | 契合度 | 备注 |
|---|---|---|---|---|---|---|---|
| **PLOS ONE**（已锁 pivot） | ✅ | **2.8**（2025 数据年/2026 JCR；2024=2.6） | Q2 | 综合性期刊 3 区 | OA，APC ≈ $2,477 | ★★★★★ | **官方明确接收阴性/null 结果、重方法有效性与伦理**；强制 Author Summary；参考文献须全作者+DOI。与本稿证据层级完美契合；Data Availability 已回填 Zenodo concept DOI 10.5281/zenodo.23031998 |

**首选逻辑**：PLOS ONE 已定，无悬念。本稿（诚实阴性 + 方法严谨 + 完整可复现包）正是其 soundness-first 收稿模型的标准契合对象。

---

## 二、同证据层级、更高 IF 的升级档（可替代 / 平行投）

| 期刊 | SCIE | 2024 JIF | JCR | 中科院 | OA/APC | 契合度 | 备注 |
|---|---|---|---|---|---|---|---|
| **Journal of Translational Medicine** (BMC) | ✅ | **7.5**（本轮核实，2024；第二版误记 9.7） | Q1 | 医学 2 区 | OA，APC ≈ £2,390 | ★★★★☆ | 有「Computational Modelling and Network Medicine」专栏；转化多组学/重定位友好，reanalysis 不嫌弃 |
| **Frontiers in Immunology** | ✅ | **5.9**（2024，免疫学 Q1；来源方差 5.9–7.3，**投稿前再核**） | Q1 | 医学 2 区（免疫学） | OA，APC CHF 3,150 | ★★★★☆ | 神经免疫–DAM 小胶质–补体主线**主题完美契合**；属证据闸门友好档 |

**升级档逻辑**：若想更高 IF 且主题更贴，可改投 JTM（7.5）或 Front Immunol（~6）；二者均为 SCIE、不嫌弃再分析，主题也贴合。但注意：Front Immunol 2024 JIF 各源略有分歧（5.9–7.3），APC 不低，投稿前务必在官网复核当年 IF 与 APC。

---

## 三、保底 / 方法友好（IF 较低、录用更稳）

| 期刊 | SCIE | 2024 JIF | JCR | 中科院 | OA/APC | 契合度 | 备注 |
|---|---|---|---|---|---|---|---|
| **BMC Bioinformatics** | ✅ | **3.3**（本轮核实，2024） | Q2（Biochemical Research Methods；Math & Computational Biology Q1） | 生物学 4 区 | OA | ★★★★☆ | BMC 系列"不以研究兴趣/影响做编辑决定，只要求科学有效"——**对阴性/方法应用型最友好**；本稿用了 XGBoost/LASSO/Boruta + 统计方法，可框为"计算方法在神经疼痛多组学的应用"。范围边界：非"新算法"，需 framing 为应用而非方法学创新 |
| **BMC Medical Genomics** | ✅ | **2.0**（本轮核实，2024；第二版误记 2.6） | Q3（Genetics） | 医学 4 区 | OA | ★★★★☆ | neurogenomics / 神经基因组友好；安全档，录用相对稳 |
| **Frontiers in Medicine** | ✅ | **3.0**（2024；2025 预测 ~3.6） | Q1（Medicine, General & Internal） | 医学 3 区 | OA，APC CHF 3,150 | ★★★☆☆ | 医学多学科综合刊，收稿广；2021 曾低度预警但 2023/2024 不在预警名单。可作为 PLOS ONE 的医学向平替 |

**保底逻辑**：若 PLOS ONE 因 APC 或篇幅犹豫，BMC Bioinformatics（最便宜、最契合方法友好）或 BMC Medical Genomics（最稳）是优质平替；Frontiers in Medicine 偏临床综合、IF 略高。

---

## 四、冲刺档（待 Stretch 数据成熟后再投，非当前首推）

| 期刊 | SCIE | 2024 JIF | 问题 / 前提 |
|---|---|---|---|
| **Journal of Neuroinflammation** (BMC) | ✅ | **10.1**（本轮核实，2024；第二版误记 11.5） | 神经免疫+DAM+补体主线**最契合**；但 IF 高、门槛高，**纯干性生信恐被要求补湿实验**。等 Visium/MD/人源 qPCR 成熟后再冲 |
| **BJA / BBI 等高 IF 发现型刊** | ✅ | —（投稿前必再核） | 高 IF 发现型刊，**当前证据层级不足以支撑其 claim 类型**，按闸门不得首推 |

---

## 五、已排除 / 范围警示

| 期刊 | SCIE | 状态 | 说明 |
|---|---|---|---|
| **PeerJ 系列**（PeerJ / PeerJ CS） | ✅ | **用户拉黑（2026-09-28）** | 投稿系统繁琐（docx 多次被图件槽误判、文件名/格式报错）。**今后一律不再推荐**，已从本版剔除 |
| **Scientific Reports** (Nature) | ✅ | **已编辑拒稿** | 本轮核实 IF **3.9**（2024，Q1；第二版误记 4.9）。属编辑新颖性/范围判定非科学缺陷；与 PLOS ONE 定位重叠，**不重复投** |
| **Scientific Data** (Springer) | ✅ | **类型不符** | IF 6.9（2024，Q1）但为**数据描述符（Data Descriptor）刊**，只收数据集说明，不收研究论文——本稿为研究论文+阴性结论，**不适用** |
| **Pain and Therapy** (Springer) | ✅ | 范围不符 | 临床/真实世界疼痛管理，干性生信+对接不匹配 |
| **Reviews in Pharmacy…** (ISSN 3069-4310) | ❌ **非 SCIE** | 掠夺性 OA 特征 | 无 JIF；**不可填报 SCI/IF** |
| **Journal of Psychology and Neuroscience** (ISSN 2693-2490) | ❌ **非 SCIE** | 掠夺性 OA 特征 | 无 JIF；**不可填报 SCI/IF** |

> 注：第二版中的 **Molecular Pain**（≈2.8–3.8）、**Frontiers in Molecular Neuroscience**（≈4.4）本轮未复核，IF 仅作指示、投稿前务必再核；二者主题（疼痛机制/分子神经）对口，可作 PLOS ONE 被拒后的疼痛专刊平替，但须先在线核实当年 SCIE+IF+预警状态。

---

## 六、关键核实来源（可追溯）

1. **PLOS ONE** — impactfactorforjournal.com / CASRAI / manusights：SCIE、2025 JIF **2.8**（2026 JCR）、Q2（Multidisciplinary Sciences）、中科院综合性 3 区；官方明确 "accepts research with negative or null results"。
2. **Journal of Translational Medicine** — 武汉大学图书馆 JCR 镜像 / enterscholar / xueshu：SCIE、2024 JIF **7.5**、Q1（Medicine, Research & Experimental 24/195）、中科院医学 2 区。
3. **Frontiers in Immunology** — 武汉大学图书馆 JCR 镜像：SCIE、2024 JIF **5.9**、Q1（Immunology）；frontiersin.org 文章内表给出 7.3（来源方差，投稿前再核）。
4. **BMC Bioinformatics** — bmcbioinformatics.biomedcentral.com 官方页：SCIE、2024 JIF **3.3**、Q2（Biochemical Research Methods）。
5. **BMC Medical Genomics** — bmcmedgenomics.biomedcentral.com 官方页：SCIE、2024 JIF **2.0**、Q3（Genetics）。
6. **Frontiers in Medicine** — frontiersin.org / justscience / ablesci：SCIE、2024 JIF **3.0**、Q1（Medicine, General & Internal 61/332）、中科院医学 3 区；2021 低度预警、2023/2024 不在预警名单。
7. **Journal of Neuroinflammation** — jneuroinflammation.com 官方页 / xueshu / justscience：SCIE、2024 JIF **10.1**、Q1（Immunology & Neurosciences）、中科院医学 1 区 Top。
8. **Scientific Reports** — nature.com/srep/about 官方信息图 + 武汉大学图书馆 JCR 镜像：SCIE、2024 JIF **3.9**、Q1（Multidisciplinary Sciences）；已编辑拒稿（非科学缺陷）。

---

## 七、投稿策略（结合新颖性自检 + SR 拒稿 + Zenodo 已发表）

1. **当前 MVP（P1–P6 纯生信）主投 = PLOS ONE**（已锁 pivot：补 Author Summary + 投稿信 + 门禁零回归 + Zenodo 可复现包 record 23031999 已发表、DOI 已回填）。若想更高 IF 且主题更贴，可改投 **Frontiers in Immunology（~6）** 或 **Journal of Translational Medicine（7.5）**——二者均在证据闸门友好档。
2. **保底平替** = BMC Bioinformatics（最便宜、最方法友好）或 BMC Medical Genomics（最稳）。
3. **等 Stretch 成熟后升级冲** = Journal of Neuroinflammation（10.1，主题最契合）。
4. **两条红线（与 novelty check 一致，投稿时不可破）**：
   - 不得称任一 hub 基因（ATF3/SPRR1A/VIP/NPY…）为"CPSP 新发现基因"——与 CCI/DRG 文献重叠；
   - 不得称对接打分"验证靶点生物学"——边界 ρ≈0.78，仅候选排序；ADRA2A 仅生物假说（全库 AUC 0.532, p=0.118 NS）。
5. **PLOS ONE 硬性** — 必含 Author Summary（已补）、参考文献全作者+DOI、可重复（Data Availability 指向 Zenodo concept DOI 10.5281/zenodo.23031998，已回填）。

---

## 八、一句话结论

> 经 2026-09-30 联网复核，本稿（纯生信再分析 + 诚实阴性重定位 + 方法学严谨 + Zenodo 可复现包已发表）的**首选 = PLOS ONE**（SCIE, 2025 JIF 2.8, Q2, 明确接收阴性结果，已锁 pivot）；同证据层级的更高 IF 升级档 = **Journal of Translational Medicine**（7.5, Q1）与 **Frontiers in Immunology**（~6, Q1，神经免疫主题完美契合）；保底 = BMC Bioinformatics（3.3）/ BMC Medical Genomics（2.0）/ Frontiers in Medicine（3.0）。*Scientific Reports* 已编辑拒稿不再投；**PeerJ 系列按用户 2026-09-28 指令拉黑、不再推荐**；JNI（10.1）等高 IF 刊须待 Stretch 补实验后再冲。以上均经本轮联网核实为 SCIE，已纠正第二版数处高估 IF（JTM 9.7→7.5、Sci Rep 4.9→3.9、JNI 11.5→10.1、BMC Med Genomics 2.6→2.0）。
