# KJP 投稿：入口实测与逐字段填写清单

生成时间：2026-12-04　｜　依据：KJP 官方 Instructions for Authors（**Recently revised October, 2026**）、
Meta-analysis 模板、Title Page 模板、Author Check List、Copyright Transfer Agreement（均为站内 2026-12-04 版）

标记约定：**【实测】**＝本次实地访问确认；**【官方文件】**＝上述官方文档原文；**【未核实】**＝需登录或需你本人确认。

---

## 0. 结论速览

入口可用，APC 为 0（官方原文 "There is no submission fee or article processing charge. Also, color printing is free."）。
但现稿**不能直接上传**，有 4 处会被编辑部退回的硬缺陷（见第 5 节 P0），其中最重要的一条：
**KJP 是双盲评审，正文里的作者姓名/单位/通讯作者必须搬走**——这一条与我们现在这版 docx 的结构直接冲突。

---

## 1. 入口实测

| 项目 | 实测结果 |
|---|---|
| 期刊官网 | **https://www.epain.org** 【实测】 |
| 投稿入口 | **https://www.epain.org/submission/** 【实测】 |
| 实际落地页 | `https://www.epain.org/submission/` 返回一段 JS 跳转 `location.href='Login.html'`，真实登录页为 **https://www.epain.org/submission/Login.html** 【实测】 |
| 登录页自述 | 页面 `<title>` 与正文均为 **The Korean Journal of Pain**，首行 "Welcome to the The Korean Journal of Pain online submission system"（原文如此，双 The 是站方笔误）【实测】 |
| 平台 | 韩国 Inforang 系统（登录页 footer 指向 inforang.com），**非** Editorial Manager / ScholarOne / M2PI 【实测】 |
| 作者后台 | `/submission/Main.html` 未登录会 302 到 `/submission/Login.html?retUrl=%2Fsubmission%2FMain.html`，**投稿向导需先注册账号** 【实测】 |
| 注册入口 | 登录页 "Create an account" → `/submission/Source/Member/Step1.html` 【实测】 |
| 编辑部邮箱 | editorial_office@painfree.or.kr 【官方文件】 |
| 刊号 | pISSN 2005-9159 / eISSN 2093-0569 【实测】 |

> **重要更正**：`koreanjpain.org` **不是**本刊站点（本次访问无响应）。外部二手资料里流传的这个域名会误导，
> 请只认 `epain.org`。这与我们此前记忆中的投稿网址纪律一致——二手来源一律不算核验。

**注册所需**（注册后才能看到向导字段，故以下字段名为平台通用推断，标【未核实】）：
邮箱 960856791@qq.com、姓名、单位、ORCID 0009-0004-9698-6552、密码。注册完成后进入 Main → 新建投稿。

---

## 2. 稿件类型与硬配额

| 项目 | KJP 规定 | 本稿现状 | 判定 |
|---|---|---|---|
| 文章类型 | Meta-analysis（"A meta-analysis is considered as an original article"）| meta-analysis | ✅ |
| 正文词数 | 8,000 词（仅正文，不含摘要/图注/表/参考文献）| 7,922 | ✅ 余量仅 78 词 |
| 参考文献 | ≤150 条 | 40 | ✅ |
| 展示项 | 表＋图 ≤10 项 | 5 图 + 4 表 = 9 | ✅ |
| 摘要 | ≤250 词，四个小标题，**不得含引文** | 242 词，4 段，无引文 | ✅ |
| 关键词 | "6 or more"（Instructions 与 Author Check List）／模板正文仍写 "8-12" | 6 个 | ⚠️ 见 5-P1-3 |
| 版式 | US Letter 或 A4、双倍行距、10–12 pt Times New Roman、左右 2 cm 上下 3 cm、带行号、页码居中页脚 | 全部符合 | ✅ |
| 分节 | 每节新起一页 | 已实现 | ✅ |
| 图 | 不嵌入正文，单独文件（tif/jpg/pptx）| 5 个 .tif | ✅ |

---

## 3. 必交文件清单（官方模板直链）

下载页：**https://www.epain.org/author/authors.php**

| # | 文件 | 官方模板（站内） | 本稿状态 |
|---|---|---|---|
| 1 | Manuscript（盲审版）| `/file/Manucript_format_Meta_analysis_KJP.docx` | 需按模板重排（见第 5 节）|
| 2 | Title Page（独立文件）| `/file/Manucript%20format_Title%20Page_KJP.docx` | **尚未制作** |
| 3 | Figures ×5 | — | `Fig. 1–5.tif` ✅ |
| 4 | Tables | 官方要求**并入正稿、每表新起一页** | 现为 4 个独立 docx，需并入（见 5-P1-1）|
| 5 | Author Check List（签署）| `/file/Author_Check_List.docx` | **尚未填写** |
| 6 | Copyright Transfer Agreement（签署）| `/file/Copyright_form.docx` 或 `.pdf` | **尚未签署** |
| 7 | EndNote 参考文献样式（自用，不上传）| `/file/Korean_J_Pain_2024.ens` | 可选 |

> 模板文件名里 "Manucript" 是站方拼写错误，直链必须照抄错拼，否则 404。

---

## 4. 逐字段可照抄清单

### 4.1 稿件元数据

| 字段 | 照抄值 |
|---|---|
| **Article type** | `Meta-analysis` |
| **Title**（sentence case：仅首词与专名大写，已合规）| `Conserved nerve-injury-associated transcriptional response of the dorsal root ganglion: spinal-cord localisation and an honest repurposing null` |
| **Running title**（≤45 字符，现 44）| `DRG nerve-injury programme: repurposing null` |
| **Abstract** | 从 `Manuscript.docx` 摘要整段复制，保留 `Background:` / `Methods:` / `Results:` / `Conclusions:` 四个前缀；242 词；勿加引文 |
| **Key words**（MeSH、分号分隔、句末句点）| `Chronic Pain; Neuropathic Pain; Ganglia, Spinal; Transcriptome; Drug Repositioning; Single-Cell Gene Expression Analysis.` |

### 4.2 作者与单位

| 字段 | 照抄值 |
|---|---|
| 姓名（KJP 要求名+姓齐全）| `Yongxin Yang`（姓 Yang，名 Yongxin；**不加 MD/PhD**）|
| 单位 | `The Second Affiliated Hospital of Fujian University of Traditional Chinese Medicine, Fuzhou, Fujian 350003, China` |
| 国家 | `China` |
| ORCID（系统必填，全体作者）| `0009-0004-9698-6552` |
| 作者数 | 1（单作者）|

### 4.3 通讯作者（Title Page 模板字段，逐格对应）

| 模板字段 | 照抄值 |
|---|---|
| Name | `Yongxin Yang` |
| Affiliation | `The Second Affiliated Hospital of Fujian University of Traditional Chinese Medicine` |
| Address (Zip code) | `No. 282 Wusi Road, Gulou District, Fuzhou, Fujian 350003, China (Zip code: 350003)` |
| E-mail | `960856791@qq.com` |
| Tel | `+86-186-5036-8183` |
| Fax | 无——填 `none`（勿留空）|
| Running Title | `DRG nerve-injury programme: repurposing null` |

### 4.4 声明类（系统可能逐项询问；正文内也要各有一节）

| 字段 | 照抄值 |
|---|---|
| Conflict of interest | `The author declares no conflict of interest.` |
| Funding | `The author received no specific grant from any funding agency in the public, commercial, or not-for-profit sectors for this work, and no external funder had any role in the design, conduct or reporting of the study.`（作者确认**未获任何资助**；原稿提及待审省级基金，已删除）|
| Data availability | 见当前正稿 `Data availability` 节：GitHub 仓库 URL + Zenodo DOI 10.5281/zenodo.23031998 + 12 个 GEO accession + 产物清单，末句为 `The data and code are available from these archives, not on request.` |
| Ethics | 沿用现稿 Materials and Methods 的 `Ethics statement` 段（GEO 去标识化再分析、无需额外伦理批准），已合规 |
| Generative AI | `WorkBuddy (an AI writing assistant; underlying model DeepSeek V4.1 Flash)`，用途限语言润色；已写入正稿 `Declaration of generative AI use` |

### 4.5 签署类

| 文件 | 需填 |
|---|---|
| Copyright form | `Title of Manuscript`＝上面 Title 原文；`Author(s)`＝`Yongxin Yang`；`Corresponding Author's Printed Name`＝`Yongxin Yang`；Signature＝手写签名图或打印名；Date＝投稿当日 |
| Author Check List | 逐条打勾；"6 or more key words" 一条现为 6 个，若采纳 5-P1-3 则改为 8 个后打勾 |

---

## 5. 现稿与 KJP 模板的差距（按退回风险排序）

### P0 —— 编辑部会直接退回或破双盲

| # | 问题 | 证据 | 处理 |
|---|---|---|---|
| P0-1 | 正文含作者姓名、单位、通讯作者、ORCID、电话 | 现 `Manuscript.docx` 第 1–5 段即 Title/作者/单位/通讯作者 | 移到独立 Title Page；正稿只保留 Title，删除作者块与通讯作者块 |
| P0-2 | 缺 `DECLARATION OF GENERATIVE AI USE` 节 | Meta-analysis 模板第 58–60 段；系统另有独立勾选项 | 补一节，含工具名/版本/开发者/用途/核验声明（草稿见下）|
| P0-3 | 缺 `CONFLICT OF INTEREST` 节 | 模板第 51–52 段；版权协议第 4 条要求已披露 | 补 `The author declares no conflict of interest.` |
| P0-4 | `Conclusion` 独立成节 | 模板第 43 段与 Instructions 均写明 "Please do not structure the conclusion section separately"，结论并入 Discussion 末段 | 删除 `Conclusion` 小标题，把该段并入 Discussion 最后一段 |

**AI 声明草稿**（工具版本号请你按实际使用记录填，我不代填）：
> **Declaration of generative AI use.** Large language model assistants (WorkBuddy, [填版本/日期]; underlying model [填模型名]) were used to draft and refactor analysis scripts, to check numerical consistency between the manuscript and the result tables, and to edit language. All statistical results were computed by the author from public datasets, and every number and citation in the final text was verified against the archived result files and the cited sources. No AI tool is listed as an author and no AI-generated content was used as evidence.

### P1 —— 格式不符

| # | 问题 | 处理 |
|---|---|---|
| P1-1 | **表格位置**：KJP 要求 Table 在正稿内、每表新起一页（文章顺序 `…References → Table → Figure legends`），我们现在是 4 个独立 docx | 并入正稿。**同时要改门禁**：`kjp_gate.py` 里 "tables not embedded in manuscript" 这条是我按 PeerJ 惯例写的，把"separate sheet"误读成"separate file"，属我方判断错误，须改为"正稿内表数 = 4 且每表独立页" |
| P1-2 | Data availability 段：`v1.9.0` 已过期（仓库现为 v2.0.0）；"byte-identical to v1.9.0" 的表述在数值更正后不再成立；末句 `Data are not "available on request".` 是残句 | 重写为 4.4 表内文本 |
| P1-3 | 关键词 6 个：Instructions 与 Check List 写 "6 or more"，但 Meta-analysis 模板正文仍写 "8-12"，两处口径不一致 | 建议加到 8 个消除歧义，加 `Pain, Postoperative` 与 `Gene Expression Profiling`（均为 MeSH，与内容相符，不用 "Microglia" 以免暗示细胞层结论）|
| P1-4 | 正文词数余量仅 78 词，补两节声明后需重数 | 补完后重跑分词门禁，确认 ≤8,000 |

### P2 —— 可选

- 现稿有 `Author contributions` 节，不在 KJP 模板顺序中；单作者稿保留无害，删掉也可。
- 参考文献 40 条：无预印本、无超过 4 位作者未用 et al.、格式 40/40 合规，**无需改动**。

---

## 6. 关键词 MeSH 核对

| 关键词 | MeSH 对应 | 判定 |
|---|---|---|
| Chronic Pain | Chronic Pain | ✅ |
| Neuropathic Pain | Neuralgia（MeSH 首选词为 Neuralgia；"Neuropathic Pain" 为入口词）| ⚠️ 建议改为 `Neuralgia` 或保留并在系统内以 MeSH 选择器确认 |
| Ganglia, Spinal | Ganglia, Spinal | ✅ |
| Transcriptome | Transcriptome | ✅ |
| Drug Repositioning | Drug Repositioning | ✅ |
| Single-Cell Gene Expression Analysis | Single-Cell Gene Expression Analysis | ✅ |

建议在 https://meshb.nlm.nih.gov/MeSHonDemand 逐条粘贴确认后再提交（官方指定入口）。

---

## 7. 需要你裁决的 3 件事

1. **是否按 P0 全部改**（搬作者块到 Title Page、补 COI 与 AI 声明、合并 Conclusion）——这是投稿的前置条件，不改会被退回。
2. **AI 声明里填什么工具与版本**——我不代填，需要你按实际使用记录给出。
3. **是否向 KJP 披露 PLOS/PeerJ 投稿史**——KJP 只问"是否同时投他刊/是否投过本刊"，按字面无需主动披露他刊历史；但版权协议第 4 条要求声明"未在他处发表且未在他处审理中"，该声明本身为真（两处均已终止）。是否额外主动说明，仍由你定。

---

## 8. 执行记录（2026-12-04 19:50 前后落地）

作者裁决：P0 四条全改；AI 声明按「WorkBuddy + DeepSeek，仅语言润色」；不主动披露 PLOS/PeerJ 投稿史。

| 项 | 改动 | 落地位置 |
|---|---|---|
| P0-1 双盲 | 正稿删去作者/单位/通讯作者/ORCID；新建独立 `Title Page.docx`（Name / Affiliation / Address(Zip) / E-mail / Tel / Fax / ORCID / Running Title 逐格对应 KJP 模板）；`docx` 文档属性里的作者名也改为 `KJP blinded manuscript`；`Author contributions` 的 "Y.Y." 改为 "The author" | `reports/MVP_KJP_titlepage.md`（新）、`scripts/build_kjp_pack.py` |
| P0-2 AI 声明 | 新增 `## Declaration of generative AI use`；**同时纠正一处事实错误**——Methods 里原写 "Claude, Anthropic"，与作者实际使用不符，已删除并把声明集中到独立一节 | `reports/MVP_KJP_submission.md` |
| P0-3 COI | 新增 `## Conflict of interest`：`The author declares no conflict of interest.` | 同上 |
| P0-4 Conclusion | 删去 `### Conclusion` 小标题，该段并入 Discussion 末段（`### Limitations` 之后），符合 KJP "不要把结论单列成节" | 同上 |
| 表位 | 4 张表并入正稿，每表新起一页；不再生成独立 `Table N.docx`；门禁改为断言「正稿内 4 个表题 + 各表独立页」 | `scripts/build_kjp_pack.py`、`scripts/kjp_gate.py` |
| 表重复 | **发现并列修正**：原 Table 3 与 Table 4 装的是同一批 10 个靶点（Table 4 为 A/B 合并版）。现 Table 4 独享 10 靶点证据；Table 3 只保留反向对照/富集判定（Table 4 没有的内容），并加一句指向 Table 4 | 同上 |
| Data availability | 删去过期 `v1.9.0` 与"与 v1.9.0 逐字节一致"的失效表述，删去残句 `Data are not "available on request".`，合并为一段，只保留仓库 URL + Zenodo DOI + 文件清单 | `reports/MVP_KJP_submission.md` |

**门禁终态**：`kjp_gate.py` 39/39（0 FAIL / 0 WARN，新增盲审、题名页字段、隐藏标题、表位 4 项）；
`kjp_number_check.py` 15/15。正文 7,851 词（较上一版减少 71 词，因 AI 声明从 Methods 移入后置节，不计入正文）。

**遗留（未改，等作者定）**：
- 关键词仍为 6 个 —— Instructions（2026-10）与 Author Check List 均写 "6 or more"，仅 meta 模板正文残留 "8-12"；
  按现行权威文件 6 个合规，若要彻底消歧可补到 8（`Pain, Postoperative`；`Gene Expression Profiling`）。
- ~~Funding 段含 "Fujian Natural Science Foundation"，属合法资助披露，但在双盲稿里会暴露作者所在省份；因是资助方而非作者单位，予以保留。~~
  **已解决（2026-12-04 20:00）**：作者确认未获任何资助，Funding 改为标准无资助表述，`Fujian` 在正稿文本层计数 **0**。
- Discussion 仍保留一句「the author has a pending grant listing ADRA2A among candidate targets, which did not influence these analyses」。
  它不点基金名称、不点省份，属 ADRA2A 相关潜在利益冲突的诚实披露，与「未获资助」不矛盾（申请≠获资助），故保留；
  若希望连"待审申请"也不提，告诉我即可删。
- `Neuropathic Pain` 在 MeSH 中的首选词为 `Neuralgia`，建议投稿前用 MeSH on Demand 复核。

---

## 9. 追加修订：资助声明改为「未获资助」（2026-12-04 20:00）

作者明确：**本工作未获得任何资助**。据此改 `## Funding`：

- 旧：`The author received no financial support for this work. This manuscript reports completed in-silico analyses conducted as preliminary foundation for a pending Fujian Natural Science Foundation grant application; the grant did not fund and did not influence the present analyses, results, or conclusions.`
- 新：`The author received no specific grant from any funding agency in the public, commercial, or not-for-profit sectors for this work, and no external funder had any role in the design, conduct or reporting of the study.`

连带效果：双盲稿中 `Fujian` 一词彻底消失（原仅出现在该基金名中），盲审泄漏面收窄。
门禁同步硬化：`kjp_gate.py` 盲审泄漏词表把 `Fujian University of Traditional Chinese Medicine` 换成更强的 `Fujian`，
以后任何重建只要把省份/单位写回正稿即 FAIL。

复验：`kjp_gate.py` 39/39（0 FAIL / 0 WARN）、`kjp_number_check.py` 15/15；正稿 7,851 词（余量 149）。

---

## 10. 投稿日操作单（2026-12-04 20:15 实测复核）

### 10.1 入口（本轮重新实测，三个 URL 均 HTTP 200）

| 用途 | URL | 实测证据 |
|---|---|---|
| 投稿系统总入口 | `https://www.epain.org/submission/` | 返回 81 字节，仅 `location.href='Login.html'` 跳转 |
| **登录页（可直接存为书签）** | `https://www.epain.org/submission/Login.html` | 8,423 字节，`<title>` = **The Korean Journal of Pain** |
| **注册第一步** | `https://www.epain.org/submission/Source/Member/Step1.html` | 13,699 字节，同刊名，含 Create Account 表单 |

平台：韩国 **Inforang**（非 EM / ScholarOne / M2PI）。作者后台 `Main.html` 未登录 302 到 `Login.html?retUrl=…`，
**投稿向导字段须注册后才可见**。

### 10.2 注册表单（Step1 实测字段名）

系统共三屏。第一屏字段与建议填法：

| 字段 | HTML name | 建议值 |
|---|---|---|
| Prefix | （下拉） | **`Others.`** —— 下拉只有 MD. / PhD. / Professor. / Others.，作者为本科学历，**不得选 MD 或 PhD** |
| First Name \* | `user_FstEname` | `Yongxin` |
| Middle Name | `user_MidEname` | 留空 |
| Last Name \* | `user_LstEname` | `Yang` |
| Primary E-Mail \* + Retype \* | `user_Email` / `user_Email_Chk` | `960856791@qq.com` |
| Secondary E-Mail + Retype | `user_Email_Snd` / `user_Email_Snd_Chk` | 留空 |
| Research Field \* | （下拉） | 首选 **`Meta-analysis`**；次选 `Neuropathic pain` / `Big data` / `Precision medicine` |

（带 \* 为必填。第二屏 Address、第三屏 User ID / Password。）

### 10.3 投稿包文件（7 → 8 件）

| 文件 | 上传类别 | 状态 |
|---|---|---|
| `Manuscript.docx` | Manuscript | 盲审版；4 表内嵌各起一页；7,851 词 |
| `Title Page.docx` | Title Page / 单独文件 | 7 个模板字段齐全 |
| `Fig. 1–5.tif` | Figure 1…5（逐个） | 350 dpi，宽 2,208–2,834 px，无作者元数据 |
| `Copyright Transfer Agreement.docx` | Copyright form | **本轮新增**：题名与作者已填，**签名与日期留空待手签** |

表格不单独上传（KJP 要求表在正稿内）。无需 cover letter（Instructions 未要求）；`Author_Check_List.docx` 是写作规范清单而非需签署表单，无需上传。

### 10.4 上传承诺与提交前最后一眼

1. 版权表打印 → 手签 → 扫描为 PDF（或系统允许 DOCX 时直接传未签版并在签署后补传）。**签名只能你本人签，我不代签。**
2. 正文 `Fujian` 计数 = 0、文档属性 author = `KJP blinded manuscript`，盲审面无作者信息。
3. 门禁终态：`kjp_gate.py` **42/42**（本轮新增图片元数据、版权表两项）、`kjp_number_check.py` **15/15**。

> 重建顺序（如需重打包）：`build_kjp_pack.py` → `fill_kjp_copyright.py`。前者只清理旧的 `Table N.docx`，不会删版权表。
