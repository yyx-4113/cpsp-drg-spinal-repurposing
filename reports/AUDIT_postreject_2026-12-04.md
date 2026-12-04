# 政策拒稿后自查备忘（PONE-D-26-48972）

日期：2026-12-04　范围：仅核验"可实测"的项。拒稿信原文与 R2 报告未在项目内，因而**不构成**对"四处数字不一致已修复"的核验。

## A. 已验证为真实状态（可复现命令见括号）

| 项 | 结果 | 证据 |
|---|---|---|
| GitHub 仓库公开可访问 | 是 | API `repos/yyx-4113/cpsp-drg-spinal-repurposing` → HTTP 200，`private: false`，`pushed_at 2026-09-29` |
| 远端存在 tag v1.8.0 | 是 | `/tags` 返回 v1.0.0–v1.8.0 九枚 |
| MANIFEST 是否被 git 跟踪 | 是（历史问题已修） | `git ls-files --error-unmatch MANIFEST.sha256` 命中 |
| DA 声明点名的 7 个产物是否在 tag v1.8.0 内 | 全部命中 | `git ls-tree -r v1.8.0` 逐条匹配 `META_bulkonly_*`、`P6_target_plausibility.json`、三份 `_R4_*` |
| Zenodo concept DOI 是否登记 | 是 | `curl -I https://doi.org/10.5281/zenodo.23031998` → 302 → zenodo.org |
| AI 使用是否披露 | 已披露（正文 + 信） | 正文 L177 指名 Claude、限定用于起草与语言润色、声明科学内容归作者、AI 不满足作者资格；cover letter L15 复述 |
| 参考文献 DOI 可解析 | 41/41 无 404 | doi.org 批量解析：17 个 2xx，其余 302/307/403（出版商反爬），仅 1 个 000 为网络超时 |
| 图件是否疑似复用/拼接 | 5 张互不相同 | 三处副本 md5 完全一致且彼此不同 |
| de-AI 改写是否产生"tortured phrases" | 风险低 | `scripts/deai_polish.py` 仅做破折号→逗号、additionally→also、Notably 删、pivotal→decisive；无同义替换式重写 |
| docx 内嵌图 | 5 张 | `inline_shapes == 5`，5 表 169 段 |

## B. 两条真实问题（非假设）

### B1（高优先）Cover letter 的"预注册"声明不被仓库支持，且被仓库反证

- 声明位置：`reports/MVP_PLOSONE_cover_letter.md:11` — "(i) The analysis was pre-specified and registered in the public repository before reporting … before any enrichment was computed"。
- 实测：仓库 `created_at 2026-09-19T07:55Z`；首个提交 `34b516f`（2026-09-19 14:19）一次性入库 **185 files / 473,333 insertions**，含全部 `scripts/p6_*` 与结果；全库共 21 次提交，无任何"先定义标准、后跑计算"的时间序列。
- 结论：该声明在仓库层面**不可证实且方向相反**（分析在前、仓库在后）。正文未作同等表述（L122 仅 "on our own pre-specified criteria"），故这是 cover letter 独有的越界声明。
- 处理：改投前必须删去 "registered in the public repository before reporting"，改为可证事实（如"selection criteria stated in the manuscript prior to result inspection"）。

### B2（低危）提交正文 ≠ 公开仓库 v1.8.0 的正文

- `git status -sb` → `main...origin/main [ahead 3]`：未推送 `ea5a51b`（全稿 de-AI 改写）、`a49006b`（投稿包组装）、`b8b2b72`（技术检查补件）。
- 后果：PLOS 收到的 Manuscript 正文与公开 tag 内 `reports/MVP_PLOSONE_submission.md` 措辞不同（数字一致）。任何"稿件与归档逐字对应"的比对都会失配。
- 处理：push 三个提交；决定是否打 v1.9.0 并在 README/CITATION 标注提交正文对应版本。

## C. 仍未能核验（诚实边界）

1. Zenodo record 23031999 的 22 个分卷是否齐全：本机 `zenodo.org` 全部 HTTP 000（不可达），仅 doi.org 302 可通。**须由作者在浏览器打开记录页确认**。
2. R2 报告点名的"四处不一致"具体所指：报告不在项目内，无法逐条对照。当前正文虽过一致性闸门，但"与自建闸门自洽"不等于"与审稿人所指吻合"。
3. 与其他并行稿件的文本重叠：未做跨项目比对。

## D. 结论

- 政策条款中最常见的三类（可用性声明与仓库不符、AI 未披露、引用不可解析）在本稿**均不成立**。
- 本稿真实存在的声明风险是 B1：一句无法自证的"预注册"。它不属于造假，但属于"声明与产物不符"，且在申诉信中复用会放大风险。
- 发澄清信的前置条件：先取得拒稿信全文与 R2 报告；仅在"自身确有需主动交代的违规"或"编辑部存在事实性错误"两种情形下才发，且不得复述 B1 类不可证声明。

---

## E. R1/R2 逐条对账（2026-12-04，取得决定信与两份审稿意见后）

决定信署名 Alejandro Torrado Pacheco（Associate Editor, PLOS Editorial Office），正文为 PLOS 出版伦理模板措辞；R1 四项全 Yes，R2 第 1/2 项为 Partly/No。故决定并非基于学术评价，但 R2 第 5 条点名的"内部一致性"与我们的自查重叠。

### E1. 仍未解决（2 处，均为 R2 第 5 条点名项）

**(1) LASSO 惩罚规则自相矛盾 —— R2 第 5 条 "LASSO penalty selection"，未修**
- 正文 Results：「The Top-800 univariate pre-screen and the LASSO penalty (**λ.1se**) were estimated once on all 72 libraries and held fixed across the 200 resamples」
- 正文 Methods：「three feature selectors: LASSO (**λ.min**, bootstrap B=100)」
- 代码事实：`scripts/p3_ml.py:98` 主选择用 `C_min`（λ.min），`nz_1se` 仅计数、不入 hub 集；`scripts/p3_hub_bootstrap.py:65,85` 明写 "fixed C_min from full data"、`lasso_nonzero(Xbs,yb,C_min)`。
- 判定：**Methods 与代码一致，Results 那句错**。R2 指出的差异不但没修，反而在 v1.8.0 里保留并新增一处矛盾。

**(2) 摘要把全基因 I² 中位数错挂到 core/508 上 —— R2 第 5 条 "statistical parameters"，未修**
- 摘要与 Author Summary：「only 508 (18.5%) persisted under random effects (**median I² 41.8%**)」
- 复算：全 16,552 基因中位 I² = 41.77；**core 2,750 = 47.95；508 集 = 0.0**
- Methods 写对了：「median I² = 41.8% across all genes」。错只在摘要的归属。

### E2. 已实质解决（11 项）
R1-1 异质性策略（DL 随机效应 + collapse 91.0% + bulk-only 63.2% + within-animal 权重披露）；R1-2 双法共识（508 存留明示，结论收敛到 2 个 resampling-stable 基因）；R1-3 配对/重复测量（14 鼠 28 库、SE 高估 11.4%）；R1-4 AUC=1.000 泄漏（out-of-fold 重选 + degenerate CI + EPV 0.15）；R1-5 仅 2/35 稳定（明写 candidate-level）；R1-7 空间基线口径（"no injury-arm spatial data available… constitutive baseline anatomical assignment"）；R1-8 CPSP 越界（标题/摘要已降级）；R1-10 miRNA 阴性解读（p=0.51 明写 underpowered）；R1m-2 术语（DRG–spinal 仅 1 处，无混用）；R2-1 立论与模型错配（同 R1-8）；R2-3 ML 可靠性（同 R1-4）。

### E3. 部分解决（6 项）
R1-6 / R2-4 组成 vs 细胞特异：Discussion 明写，**deconvolution 未做**；R1-9 对接方法学：结构选择与 exhaustiveness-1 保真度已交代并有 ChEMBL 反向对照，**无 re-docking/RMSD 位点复现**；R1m-1 摘要简化：已改非结构化 267 词，但含 65 处数字，仍偏方法密度；R1m-4 图注：Fig 2/3 有 n，**Fig 4 无样本量**、Fig 5 无化合物/靶点数；R1m-6 英文润色：仅做 de-AI 表层替换；R2-2 固定效应优先：Methods 给了论证，但**主分析仍是 FE，RE 仅敏感性**，未按"substantial reconsideration"换主模型。

### E4. R2 第 5 条四项的分项结论
- bulk-only 回收数：**已修**（core 2,512；overlap 1,737/2,750=63.2%；1,322 pure 4/4 + 415 K=3；relaxed 89.2%，均自洽）
- 实验分组描述：**已修**（GSE278227 28 库/14 鼠；GSE212311 n=6；GSE241361 n=9，抽查无矛盾）
- LASSO 惩罚选择：**未修**（见 E1-1）
- 统计参数：**未修**（见 E1-2）

### E5. 结论修正
前期备忘 D 节"三类常见触发点均不成立"仍成立；但**不能**再说"审稿意见已全部闭环"。R2 第 5 条四项中两项仍错，且其中之一是 R2 已经明确点名过、属于"未按意见修改"而非"新发现"。若改投他刊，这两处会把这句审稿意见从"数字是否一致"升级为编辑层面的"数据可靠性"判断。

---

## F. 已落实的修改（2026-12-04，经用户确认后执行）

共 6 处文本改动（4 处正文 + 2 处投稿信），未触碰任何数字结论、未改主分析模型。

| # | 文件 | 改动 | 依据 |
|---|---|---|---|
| 1 | `MVP_PLOSONE_submission.md` 摘要 | `persisted under random effects (median I² 41.8%)` → `(core median I² 48.0%; whole-gene median 41.8%)` | core 2,750 复算 47.95；全基因 41.77 |
| 2 | 同文件 Author Summary | `…to 508 genes, median I² = 41.8%)` → `…; core median I² = 48.0%, whole-gene median 41.8%)` | 同上 |
| 3 | 同文件 Results | `LASSO penalty (λ.1se) were estimated once` → `(λ.min)` | `p3_ml.py:98`、`p3_hub_bootstrap.py:65/85` 均用 C_min |
| 4 | 同文件 Fig. 4 图注 | GSE328175 后补 `23,191 Sham / 31,121 SNI nuclei across 6 samples` | 正文原已载明，仅图注缺 |
| 5 | `MVP_PLOSONE_cover_letter.md` 首段 | `benchmark for the CPSP DRG–spinal axis` → `nerve-injury-associated DRG–spinal axis, the preclinical model system most often used to study CPSP` | 与标题/摘要口径统一 |
| 6 | 同文件 Why-PLOS 段 (i) | 删 `pre-specified and registered in the public repository before reporting`，改为"设计写于已发布代码中、可对照代码核查" | 仓库 2026-09-19 建、首提交一次入库，无法支持注册声明 |

保留项（有意不改）：
- Results 中 `λ.1se = 1 gene` 一句保留 —— 它报告的是 1se 变体的敏感性结果，与 λ.min 主选择不矛盾，且反证"hub 不能依赖单一线性模型"。
- "prospectively specified" 未改：它描述分析次序，不主张公共注册，与 B1 不同类；若后续要更保守可统一改写，但会牵动 6 处措辞与闸门断言。

重建与验证：
- `python scripts/build_sr_submission_pack.py` → 重出 Manuscript.docx / Cover_Letter.docx，已同步 `PLOS_ONE_submission_v1.8.0/`
- 四道闸门：p7 70/0、gate_consistency 57/0、verify_sr_docx 47/0、gate_word ALL PASS
- docx 文本层逐条验证 6 处 HIT，3 处旧串 MISS（确认删除），inline_shapes = 5，图 350.012 DPI

遗留（需单独决定）：
- 源码已晚于 tag v1.8.0，但正文 Data availability 仍写 "released as version v1.8.0" → 现有 B2 未消除。建议打 v1.9.0 并 push 全部积压提交（本地 main 领先 origin/main 3 个提交，现再加本次改动）。

---

## G. v1.9.0 发布（2026-12-04）

- 提交 `fb14c54`（24 文件），tag **v1.9.0**（annotated，`bf51421`）；远端 `refs/heads/main` 与 `refs/tags/v1.9.0^{}` 均 = `fb14c54`，GitHub API 可见 tag 列表首位为 v1.9.0。v1.8.0 及更早 tag 保留。
- 版本号同步位置：稿件 Data Availability（2 处）、cover letter（2 处）、`CITATION.cff`（version + message）、`README.md`（2 处 + 引用段）、`.zenodo.json`、投稿包目录（`git mv` 为 `PLOS_ONE_submission_v1.9.0/`，git 识别为 rename）、`README_SUBMISSION.md`。
- **DA 声明改为显式对应关系**：Zenodo 归档快照与 v1.9.0 的 result tables/figures 逐字节一致，差异仅在稿件措辞与两处参数标签；同时删除原 "immutable version tag" 措辞（该 tag 曾被重打，不宜再称 immutable）。
- 顺带修正 README 的一处自相矛盾：正文原写 "no repository DOI is minted"，而同文件第 3 行有 Zenodo DOI badge → 改为引用 concept DOI。
- 闸门硬化：`p7_consistency_gate.py` 的 STALE_TOKENS 原为硬编码 `range(0,7)`，改为从 `CITATION.cff` 的 version 解析次版本号生成 → v1.7.0/v1.8.0 现被纳入 stale 扫描，check 数 70→72。这是"期望值派生自权威产物、禁止硬编码"的落实。
- 终态四闸门：p7 **72/0**、gate_consistency **57/0**、verify_sr_docx **47/0**、gate_word **ALL PASS**；docx 文本层 v1.9.0 ×3（MS）/×2（CL）、v1.8.0 ×0、inline_shapes 5、图 350 DPI。
- 结果文件零改动：`git diff --stat v1.8.0 -- results/tables results/figures` 为空。

---

## H. Re-docking 验证（2026-12-04，R1-9 对应）

脚本 `scripts/p6_redock_validate.py`，产物 `results/tables/P6_redock_validation.{csv,json}`。
协议与主筛选完全一致：Vina 1.2.5、scoring=vina、exhaustiveness=1、seed=42、num_modes=9、
盒心/盒径取自同一 `box.json`。判据：重原子、按原子名配对、不做叠合（in-place）的 RMSD < 2.0 Å。

### H1. 结果

| 靶点 | 共晶配体 | 可扭转键 | top-1 RMSD | best-of-9 | 判定 |
|---|---|---|---|---|---|
| TNIK | JWK | 3 | **0.21** | 0.21 | pass |
| AXL | 7YS | 3 | **0.46** | 0.46 | pass |
| ADRA2A | E3F | 3 | **1.68** | 1.68 | pass |
| ACVR1 | LU8 | 6 | 2.35 | **0.57** | 采样到、排序错 |
| GALNS | NGA（单糖） | 6 | 10.22 | 8.84 | fail |
| SLC2A1 | P33（葡萄糖类似物） | 21 | 9.63 | 6.66 | fail |
| ITPKC | I3P（肌醇三磷酸） | 15 | 8.82 | 5.59 | fail |
| SERPINE1 | RV2（肽类抑制剂） | 6 | 12.87 | 10.02 | fail |
| MAPK14 | Z83 | — | — | — | 未评估（拓扑重建失败，6 片段） |
| VASH2 | BJL | — | — | — | 未评估（拓扑重建失败，2 片段） |

汇总：可评估 8/10；top-1 通过 **3/8（37.5%）**；best-of-N 通过 **4/8（50%）**；
中位 top-1 RMSD 5.58 Å。

### H2. 分层解读（不是"协议整体失灵"）

- **刚性疏水配体（3 个可扭转键）3/3 全部重现**，RMSD 0.21–1.68 Å。这类分子构成 ChEMBL
  药物样库的主体（库过滤条件 MW 100–900、HBD ≤10、HBA ≤15、rot ≤20）。
- **ACVR1（6 个可扭转键）采样正确但排序错误**：best-of-9 0.57 Å、top-1 2.35 Å。属 top-1
  排序不稳，非搜索失败。
- **4 个高极性配体 0/4 重现**（单糖、葡萄糖类似物、肌醇三磷酸、肽类抑制剂；8.8–12.9 Å）。
- **采样不是主因**：GALNS 提高到 exhaustiveness 32（32 倍采样、20 个 mode），best 仅从
  8.84 改善到 3.79 Å，仍不达 2 Å。
- **受体质子化不是主因**：对照实验给受体补极性氢（obabel -h，GALNS 得 1611 个 HD）后重跑，
  GALNS 仍为 10.18 Å。

结论：限制来自 Vina 打分函数对糖/多磷酸/肽类化学型的适用性，以及柔性配体的 top-1 排序稳定性，
而非采样深度或受体质子化。

### H3. 对稿件的影响（必须处理，不可回避）

1. **不能声称"protocol validated across all 10 targets"**。可写的是：在药物样刚性疏水化学空间内
   协议经共晶配体重对接验证（3/3 top-1 <2 Å），该空间覆盖筛选库主体；对高极性化学型不适用。
2. **P6 阴性结论的解释范围需限定**：从"全库无稳健富集"改为"在已验证的化学空间内无稳健富集"，
   并明示糖/多磷酸/肽类配体的分数不可解释。这与稿件既有的"honest null"定位一致，不是减分项。
3. **受体 pdbqt 不含极性氢**（`obabel -xr` 未加氢，实测 HD 计数 = 0）：Vina 氢键项在这些受体上
   失效，打分绝对值不可比。已在 H2 对照实验中排除其为重对接失败主因，但**打分绝对值的解释需加
   限制说明**（正文若引用 kcal/mol 阈值，须注明为相对排序用途）。
4. **R1-9 的原始担忧部分被证伪**：exhaustiveness=1 对刚性药物样配体足够重现晶体位姿，
   "低采样导致阴性不可信"对这部分化学空间不成立；但对极性配体成立。

### H4. 技术备注（可复现性）

- 参考配体由 `ligand_ref.pdb` 经 OpenBabel 重建（原始 HETATM 无氢、部分结构元素列为空）。
  元素列缺失会使 OpenBabel 整体拒绝文件（3LFF、6J4P），脚本先归一化元素列。
- 3LFF(Z83)、6J4P(BJL) 在距离感知下被拆成 6/2 个片段，用父文件 CONECT 重建仍失败，
  故未评估。这两个靶点不参与通过率统计。
- 库内配体走 RDKit+Meeko（带极性氢），参考配体走 OpenBabel——两条预处理路径不同，
  已在 H3-3 作为限制说明。

---

## I. 改投 PeerJ：格式转换与新发现的引用错误（2026-12-04）

### I1. 转换中发现的**引文错误**（非格式问题，需修）

以 Crossref 元数据逐条比对 40 条参考文献的作者与题名，发现三处与出版记录不符：

| ref | 原稿 | Crossref 实际 | 性质 |
|---|---|---|---|
| 35 | Zhang, Y. et al. | **Xing F**, Kong C, Bai L, … | **第一作者错误**。DOI 10.1177/1744806917718753 指向的论文第一作者为 Xing F，非 Zhang。已按 Crossref 更正 |
| 13 | …cause primary erythermalgia. | …**in patients with** primary erythermalgia | 题名被改写（漏 "in patients with"） |
| 16 | A phase II randomized, double-blind, placebo-controlled, parallel-group, multicenter study of the Nav1.7 blocker PF-05089771… | **Efficacy of** the Nav1.7 blocker PF-05089771 **in a randomised, placebo-controlled, double-blind clinical study**… | 题名被改写为不存在的表述 |

处理：参考文献条目改用 Crossref 作者全名单与出版题名，源文题名仅作兜底；40 条全部保留 DOI。
**这是本轮唯一影响"引用真实性"的发现**，且属于可被任何期刊自动筛查命中的类型。

### I2. PeerJ 与 PLOS 的版式差异（均已实测官方页，不凭记忆）

- 引用为**作者—年份**、文献表按作者字母排序（PLOS 版为上标编号）。已全量重写：61 处引用组，40 条全部被引。
- **图、表必须单独上传，稿件内不得嵌入**（PLOS 相反，要求稿件内嵌图）。已拆为 `Figure 1–5.png` 与 `Table 1–3.docx`。
- 章节顺序要求 Methods 在 Results 之前（PLOS 版 Methods 在 Conclusions 之后）。已重排。
- 需行号；12 pt Times；1 英寸页边距；摘要 ≤500 词/3,000 字符（现 271 词/2,025 字符）。
- 不需要 cover letter（用 Notes to Staff 替代）——原 cover letter 里那句不可自证的"预注册"因此失去载体。

### I3. 转换脚本的两处非机械处理（否则会静默毁坏正文）

- **幂次与引用共用上标字形**：`w_i²`、`(d_i − d_FE)²`、`10⁻¹⁰`、`I²`、`τ²` 若按引用编号转换，会分别变成文献 2/4/10 的引用。已加"幂次保护"，按字面保留，并逐处核对前置字符（w/i/)/⁻/I/R/τ/α）确认无遗漏。
- **原文自带"叙述式引用 + 上标"**（`(Yin et al., 2016¹¹)`、`(Flatters et al., 2008⁴⁰)`）：需丢弃冗余上标而非二次转换，否则产生 `(Yin et al., 2016 (Yin et al., 2016))`。

### I4. 版本与 DA 声明

- 升级 v2.0.0（`CITATION.cff` / `README.md` / `.zenodo.json` / 稿件 DA）。
- **DA 措辞按实际差异重写**：不能再写"结果表与图与归档快照逐字节一致"——v2.0.0 新增了 `P6_redock_validation.csv/.json`。实测 `git diff v1.8.0 -- results/tables` 为**纯新增 2 文件、0 修改**，`figures/` 零改动，故 DA 改为"v2.0.0 新增 re-docking 产物与版式调整；既有结果表与图未改动、与归档快照逐字节一致"。

### I5. 门禁变更（venue-aware）

- 新增 `scripts/peerj_gate.py`（27 项）：无内嵌图/表、章节顺序、封面页、无上标引用、40 条文献且全部被引、摘要长度、图件几何、表文件与 35 行、行号。
- `p7_consistency_gate.py` 与 `gate_consistency.py` 原读 PLOS 稿件且假设编号文献与 Display items 表头；已改指 PeerJ 稿件，并把三处 PLOS 版式断言替换为等价 PeerJ 断言（参考文献作者—年份完整性、表源在 `MVP_PeerJ_tables.md`、图表文件数与正文引用一致）。
- `verify_sr_docx.py` / `gate_word.py` 断言 `inline_shapes == 5`，与 PeerJ 要求相反，**仅适用于已退役的 PLOS 包**，不再对 PeerJ 包运行。
- 终态：peerj_gate 27/27、p7 66/0/0、gate_consistency 57/0。

### I6. Re-docking 三段的落位（用户确认方案）

- Methods 段 → 正文 `Structure-based repurposing` 末（`Re-docking validation`，指向 Supplemental Data S1）。
- Results 段 → `Supplemental Data S1.docx`（正文不出现 "3/8"，避免被读成"协议大部分失灵"）。
- Discussion 限制句 → 并入既有 docking 限制段，明确"分数只在药物样疏水化学空间内可解释"。
