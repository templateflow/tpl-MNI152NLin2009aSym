# ANTs 6-Class Tissue Priors and Segmentations (`atlas-Tustison2019`)

Six-class brain tissue probability priors (`CSF`, `CGM`, `WM`, `SGM`, `BS`, `CBM`), six-class
Joint Label Fusion (`desc-jlf_dseg`) and Atropos (`desc-atropos_dseg`) segmentations, and the
ANTs brain extraction mask (`desc-brain_mask`) natively aligned to `tpl-MNI152NLin2009aSym`
(`res-1`, 1 mm isotropic, 197 × 233 × 189, RAS+, origin `[-98, -134, -72]` mm).

## Provenance

Curated via `scripts/curate_ants_priors.py` from `ANTs_files_for_mni_icbm152_nlin_sym_09a.zip`
(Tustison & Avants, 2019; Figshare `https://doi.org/10.6084/m9.figshare.8061914.v1`, file ID
`15023864`, MD5 `049f8ebdd1d4f2cf76ceef83b8658613`). Upstream scripts (`antsCT.sh` and
`antsJointLabelFusion6Labels.sh`) document that:

- `desc-atropos_dseg` and `desc-brain_mask` were generated with `antsCorticalThickness.sh` using
  the MNI152NLin2009aSym T1w and T2w templates and the ANTs Kirby template priors.
- `desc-jlf_dseg` (`JLF/antsJlfLabels.nii.gz`) was generated with `antsJointLabelFusion.sh` from
  15 MICCAI 2012 Multi-Atlas Labeling Challenge training subjects (`1000_3` through `1036_3`).

## Quality Fixes and Label Order Verification

- Upstream `Priors/priors1.nii.gz` (CSF) contains out-of-range values `[-0.001625, 1.0041]` and
  is clamped strictly to `[0, 1]` before `int16` scaling (`scl_slope = max / 32767`).
- Unlike `tpl-NKI` and `tpl-KirbyMultiModal`, labels `3` and `4` in both `antsJlfLabels.nii.gz`
  and `antsBrainSegmentation.nii.gz` follow the exact order of `Priors/priors1..6` (`1=CSF`,
  `2=CGM`, `3=WM`, `4=SGM`, `5=BS`, `6=CBM`), verified programmatically against the priors.

## License

Distributed under `CC-BY-4.0` per the DataCite and OAI-PMH metadata of Figshare record `8061914`.
Note that the 15 training atlases fused by `antsJointLabelFusion6Labels.sh` originate from the
MICCAI 2012 Multi-Atlas Labeling Challenge (`CC-BY-NC`, OASIS scans).
