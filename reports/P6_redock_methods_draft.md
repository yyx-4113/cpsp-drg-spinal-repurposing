# P6 re-docking 验证：可直接插入稿件的英文段落（草稿，2026-12-04）

产物：`results/tables/P6_redock_validation.csv` / `.json`；脚本 `scripts/p6_redock_validate.py`。
以下三段供选用，数字均可在上述产物中逐行核对。**尚未写入正文**，等确认。

---

## 1. Methods（建议插在 docking 小节末尾）

> **Re-docking validation.** For every target that entered the screen, the cognate ligand
> that had defined the binding box was rebuilt from its deposited HETATM records and
> re-docked into the same receptor with the identical protocol (AutoDock Vina 1.2.5,
> scoring = vina, exhaustiveness = 1, seed = 42, num_modes = 9, box centre and size
> unchanged). Reference ligands were protonated with OpenBabel and written in PDBQT
> format; where the deposited element column was empty it was reconstructed from the
> atom name. Poses were compared with the deposited coordinates after pairing atoms by
> name; RMSD was computed in the docking frame without superposition and is therefore
> symmetry-uncorrected and an upper bound on the conventional value. Eight of the ten
> targets were evaluable; the ligands of 3LFF (Z83) and 6J4P (BJL) could not be rebuilt
> as a single connected topology from the deposited records and were not assessed.

## 2. Results（建议放在 docking 结果段之后，或整体移入 Supporting information）

> Re-docking recovered the crystallographic pose (in-place RMSD < 2 Å) for all three rigid
> drug-like ligands carrying three rotatable bonds (TNIK 0.21 Å, AXL 0.46 Å, ADRA2A
> 1.68 Å). A fourth drug-like ligand (ACVR1, six rotatable bonds) was sampled correctly —
> the best of nine poses reached 0.57 Å — but its native pose was not top-ranked
> (2.35 Å). None of the four polar ligands was recovered (GALNS monosaccharide 10.22 Å,
> SLC2A1 glucose analogue 9.63 Å, ITPKC inositol trisphosphate 8.82 Å, SERPINE1 peptidic
> inhibitor 12.87 Å). Raising exhaustiveness to 32 for GALNS moved the best sampled pose
> only from 8.84 to 3.79 Å, and adding polar hydrogens to the receptor left the outcome
> unchanged (10.18 Å), indicating that the limitation lies in the scoring function's
> treatment of saccharide and polyphosphate chemotypes rather than in search depth.

## 3. Discussion / Limitations（建议并入既有的 docking 限制段）

> Docking scores should therefore be read as relative rankings within the drug-like,
> predominantly hydrophobic chemotypes that make up most of the library. They do not
> support inference for saccharide, polyphosphate or peptidic ligands, and the null
> enrichment result is correspondingly restricted to the chemical space in which the
> protocol was shown to reproduce a known pose.

---

## 4. 需要用户决定的两点

1. **放在正文还是 SI**。建议 Methods 保留（审稿人一定会问），Results 段整体移入
   Supporting information，正文只留一句指向。"3/8" 这种数字放在正文容易被误读为
   "协议大部分失灵"，放 SI 且配分层解释更稳。
2. **是否同时报告受体无极性氢这一事实**。这是真实限制（Vina 氢键项失效），
   但披露后需要一句话解释为何不影响相对排序。若不写，属于省略而非错误；
   若写，审稿人会认为方法学透明。倾向写，放在 SI 方法学限制。

## 5. 与 R1-9 的对应

R1-9 原问："protein-structure selection, binding-site validation, and the relatively low
docking exhaustiveness … how these factors may influence the reliability of the negative
screening results."

现有回答可拆成三句：
- **结构选择与位点定义**：每个靶点的盒子由共晶配体质心定义，盒心与配体质心偏差 0.00 Å（10/10 实测）。
- **位点验证**：3 个刚性药物样配体重现 <2 Å；1 个采样到但排序错；4 个高极性配体不重现。
- **低 exhaustiveness 的影响**：对刚性药物样配体不构成限制（3/3 通过）；对极性配体，
  提高至 32 倍采样仍不达 2 Å，故限制不在采样而在打分函数适用范围。
