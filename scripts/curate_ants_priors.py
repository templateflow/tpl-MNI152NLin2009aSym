#!/usr/bin/env python3
"""Curate atlas-Tustison2019 (ANTs 6-class priors, JLF/Atropos labels, brain mask) for tpl-MNI152NLin2009aSym.

Upstream archive (DataCite/OAI-PMH CC-BY-4.0):
    Tustison N, Avants B (2019). ANTs_files_for_mni_icbm152_nlin_sym_09a. Figshare.
    https://doi.org/10.6084/m9.figshare.8061914.v1
    File: ANTs_files_for_mni_icbm152_nlin_sym_09a.zip
          (https://ndownloader.figshare.com/files/15023864)
    MD5: 049f8ebdd1d4f2cf76ceef83b8658613
"""

from __future__ import annotations

import argparse
import hashlib
import pathlib
import urllib.request
import zipfile

import nibabel as nb
import numpy as np

FIGSHARE_URL = "https://ndownloader.figshare.com/files/15023864"
EXPECTED_MD5 = "049f8ebdd1d4f2cf76ceef83b8658613"
EXPECTED_SHAPE = (197, 233, 189)
EXPECTED_ZOOMS = (1.0, 1.0, 1.0)
EXPECTED_ORIGIN = (-98.0, -134.0, -72.0)

# Empirically verified UNSWAPPED order matching Priors/priors1..6 in Figshare 8061914:
# 1=CSF, 2=CGM, 3=WM, 4=SGM, 5=BS, 6=CBM
TISSUE_TSV_ROWS = [
    ("0", "Background", "BG", "0"),
    ("1", "Cerebrospinal Fluid", "CSF", "3"),
    ("2", "Cortical Grey Matter", "CGM", "8"),
    ("3", "White Matter", "WM", "2"),
    ("4", "Subcortical Grey Matter", "SGM", "9"),
    ("5", "Brainstem", "BS", "10"),
    ("6", "Cerebellum", "CBM", "11"),
]


def md5sum(path: pathlib.Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ensure_unpacked(cache_dir: pathlib.Path) -> pathlib.Path:
    unpacked = cache_dir / "unpacked" / "mni09a" / "ANTs_files_for_mni_icbm152_nlin_sym_09a"
    if (unpacked / "Priors" / "priors1.nii.gz").exists():
        return unpacked
    zip_path = cache_dir / "ANTs_files_for_mni_icbm152_nlin_sym_09a.zip"
    if not zip_path.exists():
        zip_path.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(FIGSHARE_URL, zip_path)
    actual_md5 = md5sum(zip_path)
    assert actual_md5 == EXPECTED_MD5, f"MD5 mismatch: {actual_md5} != {EXPECTED_MD5}"
    extract_root = cache_dir / "unpacked" / "mni09a"
    extract_root.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(extract_root)
    return unpacked


def load_canonical(path: pathlib.Path) -> tuple[nb.Nifti1Image, np.ndarray]:
    img = nb.load(str(path))
    can = nb.as_closest_canonical(img)
    aff = can.affine.astype(np.float64)
    assert can.shape == EXPECTED_SHAPE, f"Shape mismatch on {path.name}: {can.shape}"
    assert np.allclose(can.header.get_zooms()[:3], EXPECTED_ZOOMS, atol=1e-4), can.header.get_zooms()
    assert np.allclose(aff[:3, 3], EXPECTED_ORIGIN, atol=1e-3), aff[:3, 3]
    assert nb.aff2axcodes(aff) == ("R", "A", "S"), nb.aff2axcodes(aff)
    return can, aff


def save_unscaled_int(data: np.ndarray, aff: np.ndarray, out_path: pathlib.Path, dtype) -> None:
    rounded = np.rint(data)
    assert np.allclose(data, rounded, atol=1e-5), f"Non-integer values in {out_path.name}"
    arr = rounded.astype(dtype)
    hdr = nb.Nifti1Header()
    hdr.set_data_dtype(dtype)
    hdr.set_xyzt_units("mm")
    img = nb.Nifti1Image(arr, aff, hdr)
    img.header.set_slope_inter(1.0, 0.0)
    img.set_sform(aff, code=4)
    img.set_qform(aff, code=4)
    nb.save(img, str(out_path))


def save_scaled_prob_int16(data: np.ndarray, aff: np.ndarray, out_path: pathlib.Path) -> None:
    arr = np.nan_to_num(data.astype(np.float64), nan=0.0, posinf=1.0, neginf=0.0)
    arr = np.clip(arr, 0.0, 1.0)
    vmax = float(arr.max())
    assert 0.0 < vmax <= 1.0, f"Invalid probability max {vmax} in {out_path.name}"
    slope = vmax / 32767.0
    stored = np.clip(np.rint(arr / slope), 0, 32767).astype(np.int16)
    img = nb.Nifti1Image(stored, aff)
    img.set_data_dtype(np.int16)
    img.header.set_slope_inter(slope, 0.0)
    img.header.set_xyzt_units("mm")
    img.set_sform(aff, code=4)
    img.set_qform(aff, code=4)
    nb.save(img, str(out_path))


def write_tissue_tsv(path: pathlib.Path) -> None:
    lines = ["index\tname\tabbreviation\tmapping"]
    for row in TISSUE_TSV_ROWS:
        lines.append("\t".join(row))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cache-dir",
        type=pathlib.Path,
        default=pathlib.Path("."),
        help="Directory holding ANTs_files_for_mni_icbm152_nlin_sym_09a.zip",
    )
    parser.add_argument(
        "--out-dir",
        type=pathlib.Path,
        default=pathlib.Path(__file__).resolve().parent.parent,
        help="Target tpl-MNI152NLin2009aSym directory",
    )
    args = parser.parse_args()
    src = ensure_unpacked(args.cache_dir)
    out = args.out_dir

    # 1. Six ANTs tissue priors (clamped to [0, 1] to fix upstream priors1 [-0.001625, 1.0041])
    prior_specs = [
        ("priors1.nii.gz", "CSF"),
        ("priors2.nii.gz", "CGM"),
        ("priors3.nii.gz", "WM"),
        ("priors4.nii.gz", "SGM"),
        ("priors5.nii.gz", "BS"),
        ("priors6.nii.gz", "CBM"),
    ]
    priors_data = {}
    for src_name, label in prior_specs:
        can, aff = load_canonical(src / "Priors" / src_name)
        raw = np.asanyarray(can.dataobj).astype(np.float64)
        priors_data[label] = np.clip(raw, 0.0, 1.0)
        save_scaled_prob_int16(
            raw,
            aff,
            out / f"tpl-MNI152NLin2009aSym_atlas-Tustison2019_res-1_label-{label}_probseg.nii.gz",
        )

    # 2. Six-class Joint Label Fusion segmentation (JLF/antsJlfLabels.nii.gz)
    jlf_can, jlf_aff = load_canonical(src / "JLF" / "antsJlfLabels.nii.gz")
    jlf_raw = np.asanyarray(jlf_can.dataobj)
    jlf_seg = np.rint(jlf_raw).astype(np.int16)
    assert priors_data["WM"][jlf_seg == 3].mean() > priors_data["SGM"][jlf_seg == 3].mean()
    assert priors_data["SGM"][jlf_seg == 4].mean() > priors_data["WM"][jlf_seg == 4].mean()
    save_unscaled_int(
        jlf_raw,
        jlf_aff,
        out / "tpl-MNI152NLin2009aSym_atlas-Tustison2019_res-1_desc-jlf_dseg.nii.gz",
        np.int16,
    )
    write_tissue_tsv(out / "tpl-MNI152NLin2009aSym_atlas-Tustison2019_desc-jlf_dseg.tsv")

    # 3. Six-class Atropos segmentation (CorticalThickness/antsBrainSegmentation.nii.gz)
    atr_can, atr_aff = load_canonical(src / "CorticalThickness" / "antsBrainSegmentation.nii.gz")
    atr_raw = np.asanyarray(atr_can.dataobj)
    atr_seg = np.rint(atr_raw).astype(np.int16)
    assert priors_data["WM"][atr_seg == 3].mean() > priors_data["SGM"][atr_seg == 3].mean()
    assert priors_data["SGM"][atr_seg == 4].mean() > priors_data["WM"][atr_seg == 4].mean()
    save_unscaled_int(
        atr_raw,
        atr_aff,
        out / "tpl-MNI152NLin2009aSym_atlas-Tustison2019_res-1_desc-atropos_dseg.nii.gz",
        np.int16,
    )
    write_tissue_tsv(out / "tpl-MNI152NLin2009aSym_atlas-Tustison2019_desc-atropos_dseg.tsv")

    # 4. ANTs brain extraction mask (CorticalThickness/antsBrainExtractionMask.nii.gz)
    msk_can, msk_aff = load_canonical(src / "CorticalThickness" / "antsBrainExtractionMask.nii.gz")
    msk_raw = np.asanyarray(msk_can.dataobj)
    assert set(np.unique(np.rint(msk_raw)).astype(int).tolist()).issubset({0, 1})
    save_unscaled_int(
        msk_raw,
        msk_aff,
        out / "tpl-MNI152NLin2009aSym_atlas-Tustison2019_res-1_desc-brain_mask.nii.gz",
        np.uint8,
    )

    print("Curated atlas-Tustison2019 for tpl-MNI152NLin2009aSym successfully.")


if __name__ == "__main__":
    main()
