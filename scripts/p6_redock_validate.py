#!/usr/bin/env python
"""P6 re-docking validation (R1-9).

For every target that entered the breadth screen (status == OK in
results/tables/P6_receptors.csv), re-dock the *crystallographic* ligand that
defined the binding box back into the same receptor with the *same* protocol
used for the screen (Vina 1.2.5, scoring=vina, exhaustiveness=1, seed=42,
identical box centre/size), then measure the RMSD between the top-ranked pose
and the deposited ligand coordinates.

Purpose: a negative enrichment result is only interpretable if the protocol can
reproduce a known pose. RMSD < 2.0 A is the conventional acceptance criterion.

Implementation notes
--------------------
* Ligand protonation: the deposited HETATM records carry no hydrogens. OpenBabel
  adds them and assigns Gasteiger charges; AutoDock type assignment is done by
  OpenBabel's pdbqt writer. Atom *order* is not preserved by that round-trip,
  so atoms are paired by name; any name collision falls back to nearest-neighbour
  greedy matching and is reported.
* RMSD is reported twice: `rmsd_inplace` (no superposition, the strict metric)
  and `rmsd_fitted` (Kabsch superposition, symmetry-uncorrected). Neither is
  symmetry-corrected, so these values are upper bounds on the conventional
  symmetry-corrected RMSD.
* Vina's own reported RMSD (column 3 of REMARK VINA RESULT) is relative to the
  best pose, not to the crystal structure, so it is not used here.

Outputs
-------
results/tables/P6_redock_validation.csv
results/tables/P6_redock_validation.json
"""
from __future__ import annotations

import csv
import json
import os
import shutil
import subprocess
import sys
from typing import Dict, List, Tuple

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VINA = os.path.join(ROOT, "tools", "vina.exe")
OBABEL = shutil.which("obabel") or "obabel"
RECEPTOR_TABLE = os.path.join(ROOT, "results", "tables", "P6_receptors.csv")
REDOCK_DIR = os.path.join(ROOT, "docking", "_redock")
OUT_CSV = os.path.join(ROOT, "results", "tables", "P6_redock_validation.csv")
OUT_JSON = os.path.join(ROOT, "results", "tables", "P6_redock_validation.json")

EXH = 1
SEED = 42
NUM_MODES = 9
PASS_RMSD = 2.0


# --------------------------------------------------------------------------- #
# structure parsing
# --------------------------------------------------------------------------- #
def _element_from_name(name: str) -> str:
    letters = "".join(c for c in name if c.isalpha())
    if not letters:
        return ""
    two = letters[:2]
    if two.upper() in {"CL", "BR", "NA", "MG", "ZN", "FE", "MN", "CA", "CD", "NI", "CO", "CU"}:
        return two.capitalize()
    return letters[0].upper()


def normalise_elements(src: str, dst: str) -> str:
    """Rewrite a ligand PDB so columns 77-78 carry an element symbol.

    Some deposited structures (e.g. 3LFF, 6J4P) leave the element column blank,
    which makes OpenBabel abort the whole conversion. The element is inferred
    from the atom name; this changes no coordinate.
    """
    out = []
    for line in open(src, encoding="utf-8", errors="ignore"):
        line = line.rstrip("\r\n")
        if line.startswith(("ATOM", "HETATM")) and len(line) >= 54:
            name = line[12:16].strip()
            el = line[76:78].strip() if len(line) >= 78 else ""
            if not el:
                letters = "".join(c for c in name if c.isalpha())
                two = letters[:2].upper()
                el = (letters[:2].capitalize() if two in
                      {"CL", "BR", "NA", "MG", "ZN", "FE", "MN", "CA", "CD",
                       "NI", "CO", "CU", "SE"} else letters[:1].upper())
                line = line.ljust(76)[:76] + "%2s" % el
        out.append(line)
    open(dst, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    return dst


def sanitize_pdbqt(path: str) -> None:
    """Strip tags Vina's rigid-ligand parser rejects.

    OpenBabel emits AutoDockTools-style REMARK blocks and occasionally a COMPND
    header; Vina 1.2.5 aborts on the latter ("Unknown or inappropriate tag").
    Only the tags that define the torson tree are kept.
    """
    keep = ("ATOM", "HETATM", "ROOT", "ENDROOT", "BRANCH", "ENDBRANCH",
            "TORSDOF", "END")
    lines = [l for l in open(path, encoding="utf-8", errors="ignore")
             if l.startswith(keep)]
    if not lines or not lines[-1].startswith("END"):
        lines.append("END\n")
    open(path, "w", encoding="utf-8", newline="\n").writelines(lines)


def extract_with_conect(orig_pdb: str, lig_pdb: str, out: str) -> bool:
    """Rebuild a ligand PDB that carries the CONECT records from the parent file.

    Without CONECT, OpenBabel has to guess bond orders from interatomic
    distances. For 3LFF (Z83) and 6J4P (BJL) that guess splits the ligand into
    several disconnected fragments, which Vina then rejects. The deposited
    files do carry CONECT, so the topology can be recovered exactly.
    """
    resname = chain = resid = None
    for line in open(lig_pdb, encoding="utf-8", errors="ignore"):
        if line.startswith(("ATOM", "HETATM")):
            resname = line[17:20].strip()
            chain = line[21]
            resid = line[22:26].strip()
            break
    if resname is None:
        return False

    atoms, serials = [], set()
    for line in open(orig_pdb, encoding="utf-8", errors="ignore"):
        if line.startswith(("ATOM", "HETATM")) and \
                line[17:20].strip() == resname and line[21] == chain and \
                line[22:26].strip() == resid:
            atoms.append(line.rstrip("\r\n"))
            try:
                serials.add(int(line[6:11]))
            except ValueError:
                pass
    if not atoms:
        return False

    conects = []
    for line in open(orig_pdb, encoding="utf-8", errors="ignore"):
        if line.startswith("CONECT"):
            try:
                src = int(line[6:11])
            except ValueError:
                continue
            if src in serials:
                conects.append(line.rstrip("\r\n"))

    if not conects:
        return False
    open(out, "w", encoding="utf-8", newline="\n").write(
        "\n".join(atoms + conects) + "\nEND\n")
    return True


def count_fragments(pdbqt: str) -> int:
    return sum(1 for l in open(pdbqt, encoding="utf-8", errors="ignore")
               if l.startswith("ROOT"))


def read_pdb_ligand(path: str) -> List[Tuple[str, str, np.ndarray]]:
    atoms = []
    for line in open(path, encoding="utf-8", errors="ignore"):
        if not line.startswith(("ATOM", "HETATM")):
            continue
        name = line[12:16].strip()
        if not name:
            continue
        xyz = np.array([float(line[30:38]), float(line[38:46]), float(line[46:54])])
        el = line[76:78].strip() if len(line) >= 78 else ""
        if not el:
            el = _element_from_name(name)
        atoms.append((name, el.capitalize(), xyz))
    return atoms


def read_pose(path: str, model: int = 1) -> List[Tuple[str, str, np.ndarray]]:
    """Read one MODEL from a Vina pdbqt. Returns (name, ad4_type, xyz)."""
    atoms = []
    current = 0
    for line in open(path, encoding="utf-8", errors="ignore"):
        if line.startswith("MODEL"):
            current = int(line.split()[1])
        elif line.startswith(("ATOM", "HETATM")) and (model is None or current == model):
            name = line[12:16].strip()
            xyz = np.array([float(line[30:38]), float(line[38:46]), float(line[46:54])])
            ad4 = line[77:79].strip() if len(line) >= 79 else ""
            atoms.append((name, ad4, xyz))
    return atoms


def read_all_poses(path: str) -> List[Tuple[float, List[Tuple[str, str, np.ndarray]]]]:
    """Every MODEL as (score, atoms). Heavy atoms only."""
    poses: List[Tuple[float, list]] = []
    score = float("nan")
    buf: list = []
    current = 0
    for line in open(path, encoding="utf-8", errors="ignore"):
        if line.startswith("MODEL"):
            if buf:
                poses.append((score, buf))
            current = int(line.split()[1])
            buf = []
            score = float("nan")
        elif line.startswith("REMARK VINA RESULT"):
            score = float(line.split()[3])
        elif line.startswith(("ATOM", "HETATM")):
            ad4 = line[77:79].strip() if len(line) >= 79 else ""
            if ad4 in ("H", "HD", "HS"):
                continue
            name = line[12:16].strip()
            xyz = np.array([float(line[30:38]), float(line[38:46]), float(line[46:54])])
            buf.append((name, ad4, xyz))
    if buf:
        poses.append((score, buf))
    return poses


def read_best_score(path: str) -> float:
    for line in open(path, encoding="utf-8", errors="ignore"):
        if line.startswith("REMARK VINA RESULT"):
            return float(line.split()[3])
    return float("nan")


def read_n_models(path: str) -> int:
    n = 0
    for line in open(path, encoding="utf-8", errors="ignore"):
        if line.startswith("MODEL"):
            n += 1
    return n


# --------------------------------------------------------------------------- #
# geometry
# --------------------------------------------------------------------------- #
def kabsch_rmsd(P: np.ndarray, Q: np.ndarray) -> float:
    Pc = P - P.mean(0)
    Qc = Q - Q.mean(0)
    H = Pc.T @ Qc
    U, _, Vt = np.linalg.svd(H)
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    R = Vt.T @ np.diag([1.0, 1.0, d]) @ U.T
    Pr = (R @ Pc.T).T
    return float(np.sqrt(((Pr - Qc) ** 2).sum(1).mean()))


def pair_atoms(ref, pose):
    """Pair by atom name; on collision, greedy nearest-neighbour on remaining."""
    ref_by_name: Dict[str, List[int]] = {}
    for i, (name, _, _) in enumerate(ref):
        ref_by_name.setdefault(name, []).append(i)
    pose_by_name: Dict[str, List[int]] = {}
    for j, (name, _, _) in enumerate(pose):
        pose_by_name.setdefault(name, []).append(j)

    pairs: List[Tuple[int, int]] = []
    used_ref, used_pose = set(), set()
    for name, ridx in ref_by_name.items():
        pidx = pose_by_name.get(name, [])
        if len(ridx) == 1 and len(pidx) == 1:
            pairs.append((ridx[0], pidx[0]))
            used_ref.add(ridx[0])
            used_pose.add(pidx[0])

    rest_ref = [i for i in range(len(ref)) if i not in used_ref]
    rest_pose = [j for j in range(len(pose)) if j not in used_pose]
    ambiguous = 0
    while rest_ref and rest_pose:
        best = None
        for i in rest_ref:
            for j in rest_pose:
                d = float(np.linalg.norm(ref[i][2] - pose[j][2]))
                if best is None or d < best[0]:
                    best = (d, i, j)
        if best is None:
            break
        pairs.append((best[1], best[2]))
        rest_ref.remove(best[1])
        rest_pose.remove(best[2])
        ambiguous += 1
    return pairs, ambiguous


# --------------------------------------------------------------------------- #
# per-target routine
# --------------------------------------------------------------------------- #
def run_vina(rec_pdbqt: str, lig_pdbqt: str, box: dict, out_pdbqt: str) -> str:
    centre = box["box_center"]
    size = box["box_size"]
    cmd = [
        VINA,
        "--receptor", rec_pdbqt.replace("\\", "/"),
        "--ligand", lig_pdbqt.replace("\\", "/"),
        "--out", out_pdbqt.replace("\\", "/"),
        "--center_x", f"{centre[0]:.3f}",
        "--center_y", f"{centre[1]:.3f}",
        "--center_z", f"{centre[2]:.3f}",
        "--size_x", f"{size[0]:.2f}",
        "--size_y", f"{size[1]:.2f}",
        "--size_z", f"{size[2]:.2f}",
        "--scoring", "vina",
        "--cpu", "1",
        "--seed", str(SEED),
        "--exhaustiveness", str(EXH),
        "--num_modes", str(NUM_MODES),
    ]
    p = subprocess.run(cmd, capture_output=True, timeout=1800)
    if not os.path.exists(out_pdbqt) or os.path.getsize(out_pdbqt) == 0:
        raise RuntimeError(
            "vina produced no output (rc=%s): %s"
            % (p.returncode, (p.stderr or p.stdout)[:400].decode("utf-8", "replace"))
        )
    return " ".join(cmd)


def process(row: dict) -> dict:
    sym = row["symbol"]
    rec_dir = os.path.join(ROOT, "docking", "receptors", sym)
    ref_pdb = os.path.join(rec_dir, "ligand_ref.pdb")
    box_json = os.path.join(rec_dir, "box.json")
    rec_pdbqt = os.path.join(rec_dir, "receptor.pdbqt")
    work = os.path.join(REDOCK_DIR, sym)

    result = {
        "symbol": sym,
        "pdb_id": row["pdb_id"],
        "ligand_ref": row["ligand_ref"],
        "ligand_n_heavy_ref": row["ligand_n_heavy"],
        "status": "",
        "reason": "",
        "n_ref_atoms": 0,
        "n_pose_atoms": 0,
        "n_paired": 0,
        "ambiguous_pairs": 0,
        "element_mismatch": 0,
        "n_fragments": "",
        "topology_source": "distance-perceived",
        "vina_score": float("nan"),
        "n_models": 0,
        "rmsd_inplace": float("nan"),
        "rmsd_fitted": float("nan"),
        "pass_2A": "",
    }

    for path in (ref_pdb, box_json, rec_pdbqt):
        if not os.path.exists(path):
            result["status"] = "SKIP"
            result["reason"] = "missing " + os.path.basename(path)
            return result

    ref = read_pdb_ligand(ref_pdb)
    ref_heavy = [a for a in ref if a[1] != "H"]
    result["n_ref_atoms"] = len(ref_heavy)
    if len(ref_heavy) < 6:
        result["status"] = "SKIP"
        result["reason"] = "reference ligand too small (%d atoms)" % len(ref_heavy)
        return result

    os.makedirs(work, exist_ok=True)
    # Always normalise the element column first: a blank column 77-78 makes
    # OpenBabel refuse the file outright (seen for 3LFF and 6J4P).
    fixed_pdb = normalise_elements(ref_pdb, os.path.join(work, "lig_ref_elemfix.pdb"))
    lig_pdbqt = os.path.join(work, "lig_ref.pdbqt")
    if os.path.exists(lig_pdbqt):
        os.remove(lig_pdbqt)
    conv = subprocess.run(
        [OBABEL, fixed_pdb, "-O", lig_pdbqt, "-h", "--partialcharge", "gasteiger"],
        capture_output=True, text=True,
    )
    if not os.path.exists(lig_pdbqt) or os.path.getsize(lig_pdbqt) == 0:
        # Gasteiger assignment aborts on a few ligands whose bond orders cannot
        # be perceived from PDB records (3LFF Z83, 6J4P BJL). Vina's scoring
        # function does not use partial charges, so retry without them.
        conv = subprocess.run(
            [OBABEL, fixed_pdb, "-O", lig_pdbqt, "-h"],
            capture_output=True, text=True,
        )
    if not os.path.exists(lig_pdbqt) or os.path.getsize(lig_pdbqt) == 0:
        result["status"] = "FAIL"
        result["reason"] = "obabel conversion failed: " + (conv.stderr or "")[:200]
        return result

    # A ligand split into disconnected fragments means the bond perception
    # failed; rebuild from the parent file so CONECT records drive the topology.
    n_frag = count_fragments(lig_pdbqt)
    if n_frag > 1:
        orig = os.path.join(rec_dir, row["pdb_id"] + ".pdb")
        rebuilt = os.path.join(work, "lig_ref_conect.pdb")
        if os.path.exists(orig) and extract_with_conect(orig, fixed_pdb, rebuilt):
            os.remove(lig_pdbqt)
            subprocess.run([OBABEL, rebuilt, "-O", lig_pdbqt, "-h"],
                           capture_output=True, text=True)
            n_frag = count_fragments(lig_pdbqt)
            result["topology_source"] = "CONECT-rebuilt"
    result["n_fragments"] = n_frag
    if n_frag > 1:
        result["status"] = "FAIL"
        result["reason"] = "ligand topology could not be reconstructed (%d fragments)" % n_frag
        return result

    sanitize_pdbqt(lig_pdbqt)

    box = json.load(open(box_json, encoding="utf-8"))
    pose_path = os.path.join(work, "pose.pdbqt")
    try:
        cmd_str = run_vina(rec_pdbqt, lig_pdbqt, box, pose_path)
    except Exception as exc:  # noqa: BLE001
        result["status"] = "FAIL"
        result["reason"] = str(exc)[:300]
        return result

    pose = [(n, t, x) for n, t, x in read_pose(pose_path, 1) if t not in ("H", "HD", "HS")]
    result["n_pose_atoms"] = len(pose)
    result["n_models"] = read_n_models(pose_path)
    result["vina_score"] = read_best_score(pose_path)
    result["n_torsions"] = sum(1 for line in open(lig_pdbqt, encoding="utf-8", errors="ignore")
                               if line.startswith("BRANCH"))

    pairs, ambiguous = pair_atoms(ref_heavy, pose)
    result["n_paired"] = len(pairs)
    result["ambiguous_pairs"] = ambiguous
    ref_el = {a[0]: a[1] for a in ref_heavy}
    mismatch = 0
    for i, j in pairs:
        pe = pose[j][1]
        re_ = ref_el.get(ref_heavy[i][0], "")
        if pe and re_ and pe[0].upper() != re_[0].upper():
            mismatch += 1
    result["element_mismatch"] = mismatch

    if len(pairs) < 0.8 * len(ref_heavy):
        result["status"] = "FAIL"
        result["reason"] = "only %d/%d atoms paired" % (len(pairs), len(ref_heavy))
        return result

    P = np.array([ref_heavy[i][2] for i, _ in pairs])
    Q = np.array([pose[j][2] for _, j in pairs])
    result["rmsd_inplace"] = round(float(np.sqrt(((P - Q) ** 2).sum(1).mean())), 3)
    result["rmsd_fitted"] = round(kabsch_rmsd(P, Q), 3)

    # Sampling vs ranking: top-1 tells whether the score ranks the native pose
    # first; best-of-N tells whether the search ever reached it.
    best = None
    for sc, atoms in read_all_poses(pose_path):
        a = [(n, t, x) for n, t, x in atoms if t not in ("H", "HD", "HS")]
        pr, _ = pair_atoms(ref_heavy, a)
        if len(pr) < 0.8 * len(ref_heavy):
            continue
        Pi = np.array([ref_heavy[i][2] for i, _ in pr])
        Qi = np.array([a[j][2] for _, j in pr])
        r = float(np.sqrt(((Pi - Qi) ** 2).sum(1).mean()))
        if best is None or r < best[0]:
            best = (r, sc)
    if best:
        result["rmsd_best_of_n"] = round(best[0], 3)
        result["score_best_of_n"] = best[1]
    else:
        result["rmsd_best_of_n"] = float("nan")
        result["score_best_of_n"] = float("nan")

    result["pass_2A"] = "YES" if result["rmsd_inplace"] < PASS_RMSD else "NO"
    result["status"] = "OK"
    result["reason"] = ""
    result["_cmd"] = cmd_str
    return result


def main() -> int:
    if not os.path.exists(VINA):
        print("ERROR: vina not found at", VINA)
        return 2
    rows = [r for r in csv.DictReader(open(RECEPTOR_TABLE, encoding="utf-8"))
            if r["status"] == "OK"]
    print("targets with status=OK: %d" % len(rows))
    results = []
    for i, row in enumerate(rows, 1):
        sym = row["symbol"]
        print("[%d/%d] %s (%s, ligand %s) ..." % (i, len(rows), sym, row["pdb_id"], row["ligand_ref"]),
              end=" ", flush=True)
        try:
            res = process(row)
        except Exception as exc:  # noqa: BLE001
            res = {"symbol": sym, "pdb_id": row["pdb_id"], "ligand_ref": row["ligand_ref"],
                   "status": "FAIL", "reason": str(exc)[:300]}
        results.append(res)
        if res["status"] == "OK":
            print("score %.2f  RMSD %.2f A  (%s)" % (
                res["vina_score"], res["rmsd_inplace"], res["pass_2A"]))
        else:
            print("%s: %s" % (res["status"], res["reason"][:90]))

    cols = ["symbol", "pdb_id", "ligand_ref", "ligand_n_heavy_ref", "status", "reason",
            "n_ref_atoms", "n_pose_atoms", "n_paired", "ambiguous_pairs", "element_mismatch",
            "n_fragments", "topology_source", "n_torsions", "vina_score", "n_models",
            "rmsd_inplace", "rmsd_fitted", "rmsd_best_of_n", "score_best_of_n", "pass_2A"]
    with open(OUT_CSV, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in results:
            w.writerow({k: r.get(k, "") for k in cols})

    ok = [r for r in results if r["status"] == "OK"]
    n_pass = sum(1 for r in ok if r["pass_2A"] == "YES")
    rmsds = [r["rmsd_inplace"] for r in ok]
    bests = [r["rmsd_best_of_n"] for r in ok if r.get("rmsd_best_of_n") == r.get("rmsd_best_of_n")]
    n_best_pass = sum(1 for v in bests if v < PASS_RMSD)
    summary = {
        "protocol": {"software": "AutoDock Vina 1.2.5", "scoring": "vina",
                     "exhaustiveness": EXH, "seed": SEED, "num_modes": NUM_MODES,
                     "box": "identical to screening box (box.json per target)",
                     "receptor_protonation": "as used in the screen (no polar hydrogens added by obabel -xr)"},
        "n_targets_screened": len(results),
        "n_targets_evaluable": len(ok),
        "n_pass_2A_top1": n_pass,
        "pass_fraction_top1": round(n_pass / len(ok), 4) if ok else None,
        "n_pass_2A_best_of_n": n_best_pass,
        "pass_fraction_best_of_n": round(n_best_pass / len(bests), 4) if bests else None,
        "median_rmsd_top1": round(float(np.median(rmsds)), 3) if rmsds else None,
        "max_rmsd_top1": round(float(max(rmsds)), 3) if rmsds else None,
        "min_rmsd_top1": round(float(min(rmsds)), 3) if rmsds else None,
        "failures": {r["symbol"]: r["reason"] for r in results if r["status"] != "OK"},
        "rmsd_metric": ("atom-name-paired, symmetry-uncorrected, calculated in the docking "
                        "frame (no superposition); values are upper bounds on the "
                        "symmetry-corrected RMSD"),
    }
    json.dump({"summary": summary, "targets": results}, open(OUT_JSON, "w", encoding="utf-8"),
              indent=1, ensure_ascii=False)
    print()
    print("top-1 pass %d/%d  best-of-N pass %d/%d  median RMSD %.2f A  max %.2f A" % (
        n_pass, len(ok), n_best_pass, len(bests),
        summary["median_rmsd_top1"] or float("nan"),
        summary["max_rmsd_top1"] or float("nan")))
    print("wrote", OUT_CSV)
    print("wrote", OUT_JSON)
    return 0


if __name__ == "__main__":
    sys.exit(main())
