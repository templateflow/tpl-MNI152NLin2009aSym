# ICBM 152 Nonlinear Symmetric template, version 2009a

An unbiased, left-right symmetric average of the T1-weighted, T2-weighted and PD-weighted MRI scans
of 152 young adults from the International Consortium for Brain Mapping (ICBM), built at the
Montreal Neurological Institute (MNI) by Fonov et al. (2009, 2011), with an average T2
relaxation map.
It is one of six ICBM 2009 nonlinear templates that the MNI distributes
(https://nist.mni.mcgill.ca/icbm-152-nonlinear-atlases-2009/), and the only one with a T2
relaxation map.
All six describe the same anatomy and differ in sampling and preprocessing:
the 2009a versions were corrected for intensity non-uniformity with N3 version 1.10.1
(the 2009c versions with version 1.11), and their 1 mm grid differs from that of the 2009c
versions.

## Participants

152 healthy young adults (86 men, 66 women), aged 18 to 44 years (mean 25.0, SD 4.9),
scanned on a Philips 1.5 T Gyroscan at the MNI as part of the ICBM project
(Mazziotta et al., 1995). These are the subjects of the linear ICBM152 template.
The MNI's files of this template do not record how many scans each average used; in the
asymmetric 2009a template, the T2w, PDw and tissue probability maps average 150 of the 152
subjects (identifiers 00124 and 00125 are absent).

- T1w: spoiled gradient echo, sagittal, 140 contiguous 1 mm slices,
  TR 18 ms, TE 10 ms, flip angle 30°.
- PDw and T2w: dual-contrast fast spin echo, axial, TR 3300 ms, TE 34 ms and 120 ms,
  2 mm slices.

## Methods

Each scan was corrected for intensity non-uniformity (N3; Sled et al., 1998),
its intensities scaled linearly to the range of the ICBM152 template,
registered linearly (nine parameters) to the ICBM152 stereotaxic space with `mritotal`
(Collins et al., 1994), and brain-masked with BET (Smith, 2002).

The T1w average was then built iteratively, starting from the linear ICBM152 template:
at each iteration, every scan was registered nonlinearly to the current average with ANIMAL
(Collins et al., 1995), and a new average was computed from the registered scans,
with registrations at finer scales as the iterations went on (20 iterations until convergence).
For the symmetric template, each scan was registered twice per iteration, as it is and flipped
left to right, with the two mappings constrained to agree, and each new average was replaced by
its mean with its mirror image, so that the average is symmetric (Fonov et al., 2011).

The T2w, PDw and tissue probability maps were averaged with the deformations estimated on the
T1w scans. The tissue probability maps (CSF, GM, WM) come from a genetic tissue classification
of each T1w scan (Tohka et al., 2007), followed by a partial volume estimation that used the three
contrasts (Tohka et al., 2004). The T2 relaxation map averages the T2 values that the MNI
computed for each subject from the dual-echo PD/T2 scan. The histories recorded in the MNI's
files show each of these averages averaged again with its mirror image, and the T2 map clamped
to the range 0 to 1. The MNI does not state the unit of the T2 map or how it was fitted; its
values, 0 to 1, are consistent with seconds.

The MNI also distributes three masks, which no paper describes; the histories recorded in its
files show how they were made. The brain mask is an average thresholded at 0.5, whose inputs
are not recorded. The eye mask is the eye mask of the MNI's 6th generation
symmetric average (MNI152NLin6Sym in TemplateFlow) without the voxels inside this template's
brain mask: it covers the orbits, the face and the air around them at the lower front of the
head, not only the eyes. The face mask was resampled in 2006 from an earlier face mask of the MNI
onto a 4 mm grid that reaches below and in front of the template's image.

## Files

The files come from the MNI's NIfTI distribution (`mni_icbm152_nlin_sym_09a_nifti.zip`), in RAS
orientation, with their coordinates labelled as MNI152 space (NIfTI sform and qform codes 4).
The T1w, T2w and PDw images are stored as int16 with a scaling slope (`scl_slope` about 0.003,
`scl_inter` 0; `scripts/rescale_intensities.py`), so they read as the MNI's values within 0.0017.
The T2 map and the tissue probability maps keep the MNI's stored integers and scaling, and the
masks are stored as uint8. The eye mask is the MNI's, copied onto the grid of the other images
with zeros around it (`scripts/pad_eye_mask.py`).
The copies of the T1w, T2w and PDw added to TemplateFlow in March 2022 held the MNI's values
rescaled so that their 99.9th percentile was 10000, rounded to whole numbers; they were replaced
in December 2026.

| Files | Content |
|---|---|
| `res-1` `T1w`, `T2w`, `PDw` | The averages, at 1 mm (197 × 233 × 189 voxels) |
| `res-1` `T2map` | Average T2 relaxation map, 0 to 1 (unit not stated by the MNI) |
| `res-1` `label-{CSF,GM,WM}_probseg` | Tissue probability maps |
| `res-1` `desc-brain_mask` | Brain mask |
| `res-1` `desc-eye_mask` | Eye mask: 1 over the orbits, the face and the air around them, in a box at the front of the head (y from -4 mm), and 0 elsewhere |
| `res-4` `desc-face_mask` | Face mask, on the 4 mm grid the MNI distributes it on (46 × 32 × 59 voxels); about three quarters of its ones lie outside the field of view of the other images |

## License

The template is distributed under the MNI's copyright notice (`LicenseRef-HPND-MNI`, in `LICENSE`).

## References

- Collins DL, Neelin P, Peters TM, Evans AC (1994). Automatic 3D intersubject registration of MR
  volumetric data in standardized Talairach space. J Comput Assist Tomogr 18(2):192-205.
  https://doi.org/10.1097/00004728-199403000-00005
- Collins DL, Holmes CJ, Peters TM, Evans AC (1995). Automatic 3-D model-based neuroanatomical
  segmentation. Hum Brain Mapp 3(3):190-208. https://doi.org/10.1002/hbm.460030304
- Fonov VS, Evans AC, McKinstry RC, Almli CR, Collins DL (2009). Unbiased nonlinear average
  age-appropriate brain templates from birth to adulthood. NeuroImage 47(S1):S102.
  https://doi.org/10.1016/S1053-8119(09)70884-5
- Fonov V, Evans AC, Botteron K, Almli CR, McKinstry RC, Collins DL (2011). Unbiased average
  age-appropriate atlases for pediatric studies. NeuroImage 54(1):313-327.
  https://doi.org/10.1016/j.neuroimage.2010.07.033
- Mazziotta JC, Toga AW, Evans A, Fox P, Lancaster J (1995). A probabilistic atlas of the human
  brain: theory and rationale for its development. NeuroImage 2(2):89-101.
  https://doi.org/10.1006/nimg.1995.1012
- Sled JG, Zijdenbos AP, Evans AC (1998). A nonparametric method for automatic correction of
  intensity nonuniformity in MRI data. IEEE Trans Med Imaging 17(1):87-97.
  https://doi.org/10.1109/42.668698
- Smith SM (2002). Fast robust automated brain extraction. Hum Brain Mapp 17(3):143-155.
  https://doi.org/10.1002/hbm.10062
- Tohka J, Zijdenbos A, Evans A (2004). Fast and robust parameter estimation for statistical
  partial volume models in brain MRI. NeuroImage 23(1):84-97.
  https://doi.org/10.1016/j.neuroimage.2004.05.007
- Tohka J, Krestyannikov E, Dinov ID, MacKenzie-Graham A, Shattuck DW, Ruotsalainen U, Toga AW
  (2007). Genetic algorithms for finite mixture model based voxel classification in neuroimaging.
  IEEE Trans Med Imaging 26(5):696-711. https://doi.org/10.1109/TMI.2007.895453
