# BMC Medical Genomics 投稿包说明（2026-12-04）

## 1. 期刊事实（全部联网核实，附来源）

| 项目 | 值 | 来源 |
|---|---|---|
| 全名 | BMC Medical Genomics | 期刊主页 |
| eISSN | 1755-8794 | 期刊主页 |
| 收录 | SCIE、MEDLINE、PubMed Central、Scopus、DOAJ | 期刊主页 Abstracting & indexing 列表 |
| Journal Impact Factor | **2.6（2025）**；5 年 2.4 | 期刊主页 Journal metrics |
| 范围 | 人类健康与疾病相关的基因组学/多组学，含**医学数据的新生物信息学方法**、神经基因组学、药物基因组学 | 期刊主页 Overview |
| APC | **£2,490 / $3,290 / €2,890**，另加当地税 | Fees and funding 页（2026-12-04 读取） |
| 评审方式 | **单盲**（作者信息在正文内，无需匿名） | 需在正文列全部作者与单位 |
| 首次决定中位时间 | 3 天 | 期刊主页 |

> **APC 说明（务必先看）**：期刊参加 Springer Nature「国家分档 APC」试点，理论上中国作者可能适用低于标准的费率；
> 但该页面的国家分区表由脚本动态加载，**我无法核实中国大陆属于哪一档，也无法核实本刊是否在试点 68 刊名单内**。
> 系统在接受后、付款前会显示实际金额，届时才算准数。按标准价计约合人民币 2.3 万元。

## 2. 投稿入口（实测）

| 项 | 内容 |
|---|---|
| 入口 | `https://submission.springernature.com/new-submission/12920/3` |
| 实测结果 | 打开即跳转 Springer Nature 登录页，页面标题下明写 **"Log in, or register a new account to continue with your submission to BMC Medical Genomics"** |
| 平台 | Springer Nature SNAPP（**不是** Editorial Manager；BMC 系列已整体迁移） |
| 期刊 ID | `12920`（来自 `link.springer.com/journal/12920`） |
| 登录方式 | 邮箱注册，或 **ORCID 直接登录**（推荐，ORCID 0009-0004-9698-6552） |

## 3. 包内文件（7 件）

| 文件 | 用途 |
|---|---|
| `Manuscript.docx` | 单文件完整稿：题名页 + 摘要 + 正文 + Declarations + Additional files 清单 + 41 条文献 + 图注 + 4 张表 |
| `Fig. 1–5.tif` | 350 dpi LZW TIFF，宽 2,208–2,834 px，无作者元数据 |
| `Additional file 1.docx` | 补充表 S1–S7（13 个表对象），文内已按 BMC 要求以 "Additional file 1" 引用 |

BMC 不要求单独题名页文件，也不要求 cover letter。

## 4. 与 KJP 版的结构差异（不是换皮，是重排）

| 项 | KJP 版 | BMC 版 |
|---|---|---|
| 评审 | 双盲，题名页分离 | **单盲**，作者块并入正文 |
| 首节标题 | Introduction | **Background** |
| 方法节标题 | Materials and Methods | **Methods** |
| 结论 | 禁止单列，并入 Discussion 末段 | **必须有独立 Conclusions 节**（已从 Discussion 拆出） |
| 伦理 | 只写"已述批准"，批号"未照录" | **必须写出委员会名与批号** → University Health Network REB # 16-5759-BE |
| 声明 | COI / Funding / AI 三节 | **Declarations 七个固定小标题** |
| AI 声明 | 独立一节 | **移入 Methods**（BMC 规定写在方法里） |
| 文献格式 | NLM（`Br J Anaesth 2008; 101: 77-86.`） | Vancouver（`Br J Anaesth. 2008;101:77-86.`） |
| 补充材料 | KJP 无此类别，挂 Zenodo | **Additional file 1**，随文出版 |
| 数据可用性 | 自由表述 | 必须用 BMC 模板句 "The datasets supporting the conclusions of this article…" |

## 5. 本次转换做了什么（可复核）

- 以 **KJP 现稿**（已含 0676749 的三处数字修正）为源，不从更早的长版恢复，避免复活 LPL / CACNA2D1 旧错。
- 参考文献 40/40 全部转为 Vancouver；两条（Eagles 2022、Haque 2024）原为作者-年份格式，已重写为 Vancouver；新增第 41 条（Lively 2022，人源数据集原始研究，用于支撑伦理批号）。
- Methods 里原 `Ethics statement` 子节删除，避免与 Declarations 的伦理段**互相矛盾**（旧句说"批号未照录"，新段给出批号）。
- 摘要移除 KJP 的 MeSH `Key Words` 行，只保留一条 BMC 格式关键词列表（6 个，限 3–10）。
- 竞争利益节增补一句 ADRA2A 待审基金的披露，与正文 Results 的同一披露互相对应，未删除正文原句。

## 6. 门禁结果

- `scripts/bmc_gate.py`：**42 项，PASS 40 / FAIL 0 / WARN 0**（另 2 项 INFO：正文词数、文档属性）
- `scripts/kjp_number_check.py reports/MVP_BMC_submission.md`：**15/15**（数字经转换后逐项重推仍吻合）
- KJP 版回归：15/15，未受本次改动影响

重建顺序：`convert_to_bmc.py` → `build_bmc_pack.py` → `bmc_gate.py`。

## 7. 四项未决，需作者裁决

1. **APC 是否承担**（标准价约 ¥2.3 万；KJP 为 0）。这是选刊的第一决策项。
2. **范围风险**：Research article 条款写明 *"non-commissioned pooled analyses of selected published research will not be considered"*。
   本文是对**原始 GEO 表达矩阵**的再分析（非对已发表结论的合并），可辩护；但编辑可能据此桌拒。建议 cover letter 里主动一句划清界限。
3. **数据集须进参考文献**：BMC 政策要求"所有公开数据集须在参考文献中带 accession 完整著录"。
   目前 12 个 GEO 数据集只在 Methods 与 Availability 中以致号出现，仅 GSE158825 有对应文献（第 41 条）。
   补齐需再添 11 条（每个 GEO series 一条），是否补由作者定。
4. **"X, et al." 写法**：BMC 示例是列前 6 位作者再 et al.；本稿多数条目只列 1 位作者即 et al.
   补齐需逐条回查原作者名单（40 条），工作量较大但可行。
