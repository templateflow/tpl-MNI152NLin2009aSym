"""Write the eye mask of an MNI ICBM 2009a template on the grid of its other res-1 images.

The MNI distributes the eye mask (mni_icbm152_t1_tal_nlin_*_09a_eye_mask.nii) on a box of
197 x 103 x 74 voxels that starts at y = -4 mm, the box of the 6th generation eye mask. The
box lies on the same 1 mm lattice as the template's other images (197 x 233 x 189 voxels
from -98, -134, -72 mm), inside their field of view. This script copies the mask into that
grid and fills the rest with 0: no value is interpolated, and the ones are the MNI's voxels.
The output is uint8 (0 and 1), with the header of the MNI's file, sform and qform codes 4
(MNI152) and millimetre units.

Usage: python pad_eye_mask.py EYE_MASK REFERENCE OUT_FILE
e.g.   python pad_eye_mask.py mni_icbm152_t1_tal_nlin_sym_09a_eye_mask.nii \
           mni_icbm152_t1_tal_nlin_sym_09a_mask.nii \
           tpl-MNI152NLin2009aSym_res-1_desc-eye_mask.nii.gz
"""

import sys

import nibabel as nb
import numpy as np

src, ref, out = sys.argv[1:4]
eye, grid = nb.load(src), nb.load(ref)
# Voxel of the reference grid where the eye box starts
offset = np.linalg.inv(grid.affine) @ eye.affine
start = offset[:3, 3]
if not (
    np.allclose(offset[:3, :3], np.eye(3))
    and np.allclose(start, np.round(start))
    and np.all(np.round(start) >= 0)
    and np.all(np.round(start) + eye.shape[:3] <= grid.shape[:3])
):
    raise SystemExit(f'{src} is not a box of the grid of {ref}')
i, j, k = np.round(start).astype(int)
mask = np.zeros(grid.shape[:3], dtype=np.uint8)
mask[i : i + eye.shape[0], j : j + eye.shape[1], k : k + eye.shape[2]] = (
    eye.get_fdata() > 0.5
)
hdr = eye.header.copy()
hdr.set_data_dtype(np.uint8)
nii = nb.Nifti1Image(mask, grid.affine, hdr)
nii.header.set_slope_inter(1.0, 0.0)
nii.header.set_sform(grid.affine, 4)
nii.header.set_qform(grid.affine, 4)
nii.header.set_xyzt_units(xyz='mm')
nii.to_filename(out)
