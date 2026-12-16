# Reproduction notes

The manuscript uses the scripts, configs, figures, and aggregate results in this
tree. The release tree excludes original ECG recordings, model checkpoints, and
per-record predictions. Older Git history may contain earlier prediction files. Download the versioned datasets under their PhysioNet terms
and regenerate the checkpoints and predictions before rerunning the analyses.
Use a separate output directory for each run. The individual run notes describe
the exact settings and provenance, including any external compute requirements.

## Start here

```powershell
pip install -r requirements.txt
python data/download.py ptbxl
python train_baseline.py
python train_baseline.py baseline_clean_100hz.yaml --output-dir outputs/baseline_clean_100hz
python run.py sweep_adc_bits.yaml --output-dir outputs/sweep_adc_bits
python run.py sweep_adc_bits_100hz.yaml --baseline-dir outputs/baseline_clean_100hz --output-dir outputs/sweep_adc_bits_100hz
python -m analysis.audit_release_tree
python -m analysis.audit_publication_artifacts
```

The default baseline uses the official PTB-XL folds. It needs a PyTorch build
appropriate for the machine. The 100 Hz baseline, DSP baseline, and later
experiments have separate commands and output paths in their run notes. The
scripts use patient IDs only for grouping the bootstrap; the published artifacts
contain aggregates and hashes rather than patient-level predictions.

## Experiment map

| Study | Run notes |
|---|---|
| Clean, filtering, quantization, mismatch | [README](../README.md), [CMRR × ADC](../notes/runs/2026-12-11-cmrr-adc-interaction.md) |
| Downsampling and anti-aliasing | [Anti-alias sweep](../notes/runs/2026-12-11-antialias-classifier.md) |
| Analog versus notch | [Notch comparison](../notes/runs/2026-12-11-cmrr-digital-notch-comparison.md), [frequency offsets](../notes/runs/2026-12-12-cmrr-notch-frequency-sensitivity.md), [recorded reference](../notes/runs/2026-12-12-cmrr-notch-reference-filter-effect.md) |
| Recorded noise and ADC | [PTB-XL](../notes/runs/2026-12-10-recorded-noise-adc-interaction.md), [Ningbo](../notes/runs/2026-12-10-ningbo-recorded-noise-adc-interaction.md) |
| Recorded noise and nominal chain | [Nominal](../notes/runs/2026-12-12-recorded-noise-afe-adc-interaction.md), [high-pass](../notes/runs/2026-12-12-recorded-noise-afe-filter-cutoff-interaction.md), [low-pass](../notes/runs/2026-12-12-recorded-noise-afe-lowpass-cutoff-interaction.md), [SNR](../notes/runs/2026-12-12-recorded-noise-afe-snr-interaction.md) |
| ADC range and added noise | [Range](../notes/runs/2026-12-13-recorded-noise-afe-adc-range-interaction.md), [noise](../notes/runs/2026-12-13-recorded-noise-afe-analog-noise-stress.md) |
| Independent ADC-input noise fields | [Protocol](../notes/runs/2026-12-15-recorded-noise-analog-noise-realizations-protocol.md), [results](../notes/runs/2026-12-16-recorded-noise-analog-noise-realizations-results.md) |
| Classifier families | [Original](../notes/runs/2026-12-13-recorded-noise-afe-classifier-families.md), [shared draws](../notes/runs/2026-12-16-recorded-noise-classifier-family-results.md) |
| Age and recorded sex | [Subgroup analysis](../notes/runs/2026-12-13-cmrr-demographic-robustness.md) |

## Data attribution and release snapshot

PTB-XL v1.0.3 and the ECG Arrhythmia/Ningbo v1.0.0 data are available under
CC BY 4.0. The MIT-BIH Noise Stress Test Database v1.0.0 uses ODC-By 1.0.
Cite the original publications and versioned datasets listed in the
[manuscript](manuscript.md#references). Dataset links and terms are available from
[PTB-XL](https://physionet.org/content/ptb-xl/1.0.3/),
[ECG Arrhythmia](https://physionet.org/content/ecg-arrhythmia/1.0.0/), and
[NSTDB](https://physionet.org/content/nstdb/1.0.0/).

Public summaries store SHA-256 fingerprints of ordered cohort IDs. The hash
uses signed little-endian 64-bit integers in record order. Analysis scripts
check regenerated prediction IDs against these fingerprints. Patient-level
outputs remain in the local output directories. Some older commits contain
prediction archives, so a source snapshot excludes Git history. Removing old
public history would require a separate coordinated decision.

After committing the intended release revision, build a checked snapshot with
`python -m analysis.build_release_archive --ref HEAD --output outputs/releases/afe-autopsy.zip`.
The command validates the archive and writes its SHA-256 and commit ID beside
it. It refuses to overwrite existing files. The snapshot is local and has no
permanent identifier until deposited in an archive service.

The shared classifier bootstrap and the earlier classifier analysis use different
draws. The point reconciliation checks their estimates, not equality of their
intervals. The reproduction commands in the notes require the saved model and
prediction inputs from the preceding runs. NRP job manifests document the
cluster environment and pinned code revisions used for the reported runs.

To render the internal PDF with an installed Google Chrome:

```powershell
pip install -r paper/requirements-render.txt
python -m analysis.render_manuscript
```

The renderer uses the Markdown source and local figures, preferring the vector PDF when available. Change `--ref` when
rendering a different branch or release. The PDF is for internal review; apply
the selected venue's template before submission.

The publication audit checks manuscript links, figure captions, selected study
numbers, the classifier reconciliation, and the independent-field results against
committed aggregates. Run `python -m analysis.audit_publication_artifacts` from
the repository root. It does not rerun inference or replace review of the
scientific claims.
