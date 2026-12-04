# Phase 3.13 — Synthetic Input Diagnostics and Publication Handoff

**Date:** 2026-11-02  
**Manuscript:** #3, Hybrid Horizontal–Vertical Trust Modeling  
**Continuity:** Follow-up to [Phase 3.11](./12-Phase3.11_Implementation_Chronicle_and_Reproducibility_Recovery.md) and [Phase 3.12](./13-Phase3.12_Latest_Full_Run_Results_Quality_Audit.md). The earlier [Stage 2A data-generation audit](../../input_synthesis_data/Data_Generation_Audit_Report_Stage2A.md) remains the historical audit record and is not overwritten here.  
**Scope:** Correct the input-diagnostic evidence and manuscript description; generate reproducible input diagnostics and refresh the S1/S3 correlation figures from archived outputs.  
**Simulation status:** No S1, S2, or S3 simulation was launched. Archived simulation result files were not edited.

## 1. Outcome and evidence boundary

The former `trust_factor_pairplot_binary.png` is not a plot of the project’s generated copula inputs and is not evidence of malfunction detection. Its generator, `analysis/image_fixes/synthetic_image_generator.py`, independently creates 200 synthetic points, constructs four hand-written features, and labels a point “Adversarial” using thresholds on reliability, packet loss, and latency. It does not call the device generator, use the archived simulation inputs, or label malfunctioning devices. The prior Appendix text incorrectly described this artificial plot as a copula validation and normal-versus-malfunctioning separation.

The replacement input diagnostics are generated from the existing Manuscript #3 S2 input-generation order and existing generator implementations. They are a **retrospective reconstruction** from the current `manuscript3` configuration and source, using seed `113231`; historical per-seed raw input files and contemporaneous effective-configuration snapshots were not archived. The dataset is therefore reproducible from the recorded source/configuration/environment, but it must not be presented as the exact byte-for-byte input dataset used by archived seed 113231.

The S1 and S3 `trust_correlation_m1.png` figures were separately regenerated from the archived representative trust trajectories and corresponding seed cohort indices. These are output visualizations, not new experiments.

## 2. Existing S2 input path reconstructed

The diagnostic workflow follows the relevant calls in `simulation_scenarios/vertical_only.py`:

1. `TrueCopulaDataGenerator(config, seed=113231)` generates 1,000 device records.
2. The S2 malfunction ratio is zero, so every device is in the normal cohort and no malfunction observations are injected.
3. `InfrastructureDataGenerator` generates 10 MEC servers, 3 cloud servers, **5 radio nodes** (the S2 scenario's hard-coded count), and 15 WAN nodes.
4. `VerticalOnlySimulation.generate_service_quality_data()` generates baseline per-device latency, availability, and throughput. The current S2 method skips malfunction-specific degradation for its zero-malfunction cohort and clips latency to `[10, 200]`, availability to `[0.5, 1.0]`, and throughput to `[10, 500]`. Trust computation and time-step processing are not run.

The diagnostic produces the following files:

| Output | Contents |
|---|---|
| `s2_device_inputs.csv` | All generated device records, including the four copula fields and generated hardware/utilization fields. |
| `s2_infrastructure_inputs.csv` and `.json` | The generated S2 component records, retaining per-layer identity and source fields. |
| `s2_service_quality_baseline.csv` | Baseline latency, availability, throughput, in device-index order, before scenario-specific changes. |
| `device_rank_correlation_comparison.csv` | Pairwise hard-coded latent target, implied Spearman target, observed sample Spearman value, and residual. |
| `input_diagnostics_manifest.json` | Seed, call-path statement, source/configuration hashes, runtime versions, sample summaries, and generated-file hashes. |

The six PNG diagnostics are under `docs/images/simulation/input_diagnostics/`:

1. `trust_factor_pairplot.png` — the four actual copula-generated device fields, without class coloring.
2. `device_marginal_diagnostics.png` — sample histograms versus the configured marginal transformations, including clipping-boundary mass and two-sample KS distances.
3. `device_rank_correlation_diagnostics.png` — implied copula rank targets alongside observed sample rank correlations.
4. `infrastructure_trust_by_layer.png` — generated component trust by layer.
5. `infrastructure_attribute_distributions.png` — native-unit numeric infrastructure attributes.
6. `service_quality_baseline_distributions.png` — baseline QoS against quantile-reference curves from the configured distributions.

The same six files and data are saved under `results/input_diagnostics/M3-14050811-full/` and `docs/images/M3-14050811-full/simulation/input_diagnostics/` for the versioned artifact package.

## 3. Verified diagnostic findings

The recorded output manifest gives the following sample facts (n=1,000 devices):

| Device input | Mean | Standard deviation | KS distance vs configured transformed marginal | At clipping limits |
|---|---:|---:|---:|---:|
| Trust | 0.7002 | 0.1430 | 0.0211 | 0.0% |
| Latency (ms) | 29.7634 | 40.8397 | 0.0412 | 0.2% upper |
| Reliability | 0.8025 | 0.0954 | 0.0233 | 1.9% upper |
| Signal strength (dBm) | -70.2098 | 9.5769 | 0.0283 | 2.0% lower; 0.1% upper |

These are descriptive sample-to-reference distances, not p-values or proof of a universal fit. The configured transformed marginals already include clipping. The generator's hard-coded latent pairwise correlations are converted to their implied Gaussian-copula Spearman targets before comparison; the maximum absolute observed residual in this sample is `0.0725`. The configuration scalar `copula_rank_correlation=0.3` is recorded but does not parameterize the generator's pairwise latent matrix.

Infrastructure input records total 33 components (10 MEC, 3 cloud, 5 radio, 15 WAN). `InfrastructureDataGenerator` draws the infrastructure fields independently from layer-specific uniform ranges; it does not apply the device Gaussian copula or model infrastructure-failure distributions. Attribute counts vary because fields are layer-specific. These are healthy generated baseline component values, not the failure schedule or component trust response.

QoS generation is separate from the copula device fields. The base generator draws exponential latency, beta availability, and gamma throughput; the current S2 method then clips those values. In this 1,000-device S2 input sample, latency has mean `57.645 ms` (range `10.17–200`), availability mean `0.8175` (range `0.5–1.0`), and throughput mean `98.089` (range `10–449.61`). The plots show the actual clipped S2 input values against quantile-reference curves from the unclipped base distributions, making the clipping mass visible. These figures do not represent infrastructure propagation.

The Phase 3.11 chronology records a random 10% per-device QoS perturbation in an earlier S2 path. The current checked-in `VerticalOnlySimulation.generate_service_quality_data()` does not perform that random-subset perturbation; it generates baseline QoS, skips malfunction-specific degradation for S2's empty cohort, and clips the arrays. Because the archived run lacks its exact source/configuration snapshot and raw inputs, this current-code observation does not establish whether the historical archived inputs included the earlier perturbation. The reconstruction records the current path only.

## 4. Manuscript and visualization corrections

`docs/sections/appendix.tex` now:

- removes the unsupported binary-class/coplanar-validation claim;
- describes the plotted inputs as actual generator outputs with no behavior labels;
- distinguishes device copula fields, infrastructure attributes, and baseline QoS;
- records that this is a retrospective reconstruction and not an archived per-seed input;
- adds figures for marginal/clipping behavior, rank-correlation targets, infrastructure attributes, and baseline QoS.

S1 and S3 correlation heatmaps now use the same `coolwarm` blue-white-red palette and fixed `[-1, 1]` scale. They were regenerated from `results/S1_HorizontalOnly/M3-14050811-full/trust_evolution.csv` with `seed-113201.json` cohort indices and `results/S3_JointTrust/M3-14050811-full/joint_trust_evolution.csv` with `seed-113261.json` indices. Both root scenario images and the `M3-14050811-full` copies were refreshed. The underlying data and cohort labels were not changed.

The older `Shared_Simulation_Data_Generator/docs/05-Input_Data_Validation_Strategy.md` is a 2025-12-01 strategic-planning document. Its numerical measurement-noise, temporal-noise, quantization, and precision values are proposals, not verified settings in the input generators used here. They are not added to this diagnostic dataset or represented as executed simulation behavior. This does not imply that no stochastic variation exists elsewhere: the current horizontal CRF trust implementation contains separate Gaussian perturbations with standard deviations 0.05 and 0.03. Those are trust-computation operations, not the planning document's proposed input measurement/quantization model, and are not executed by this input-only diagnostic. The Phase 3.13 report is copied beside that historical strategy in the Shared Generator publication folder to make the distinction explicit without erasing the original.

The S3 correlation image remains predominantly red because its archived joint-trust trajectories are positively correlated. With the fixed `[-1, 1]` scale, that color now has a consistent quantitative meaning and is directly comparable with S1; it is not an autoscaling artifact or evidence of an input-copula correlation matrix.

## 5. Reproducibility record

The generated manifest records source commit `2b00d31d3f3ca9d38279caf08c6ca1e360a34f12`, configuration-file hashes, generator-module hashes, the diagnostic-script hash, output data and figure hashes, and the Python/NumPy/pandas/SciPy/Matplotlib/Seaborn/Synthia versions. The current generator modules and selected configuration hashes—not the source commit alone—are the reproducibility anchors, because the diagnostic workflow itself was added in this phase and working-tree changes may exist.

Reproduction command from the main repository root:

```powershell
.\venv\Scripts\python.exe -m simulation_data.input_diagnostics --seed 113231
```

Default outputs are the unversioned manuscript figures in `docs/images/simulation/input_diagnostics/` and the input files/manifest in `results/input_diagnostics/M3-14050811-full/`. The versioned copies are publication artifacts and should be refreshed only after checking their manifest hashes.

## 6. Gate status and publication handoff

| Gate | Status | Evidence / limitation |
|---|---|---|
| Replace the invalid binary pairplot as manuscript evidence | **Passed** | Appendix text uses actual generator outputs and no synthetic device-class labels. |
| Reproducibly generate broader input diagnostics | **Passed for reconstructed sample** | Full-size 1,000-device S2 generator path; manifest contains source, config, environment, data, and figure hashes. |
| Confirm exact historical raw input provenance | **Not passed** | The historical run did not archive raw per-seed input files or effective-config snapshots. |
| Compare S1 and S3 correlations on the same visual scale | **Passed** | Both use the same fixed correlation scale and archived representative outputs. |
| Establish failure-to-component-to-device path propagation from these figures | **Not established** | Input diagnostics contain no device-to-component assignment, failure event, or trust time series. Refer to Phase 3.12 for the implementation limitation. |
| Run a simulation or alter archived results | **Not done by design** | No simulation launched; archived results untouched. |

The updated appendix, diagnostic report, input data, and diagnostic figures have been copied to both publication folders and verified against the source output hashes:

- `D:\Manuscript_Publication\Shared_Simulation_Data_Generator`
- `D:\Manuscript_Publication\Manuscript3_HV_TrustModeling`

Both packages now contain `data/input_diagnostics/M3-14050811-full/`, the Phase 3.13 report, and the six input-diagnostic images in unversioned and versioned image folders. The Manuscript #3 package also contains the updated `docs/sections/appendix.tex` and regenerated S1/S3 correlation figures at the root and version-specific scenario paths. The old synthetic binary image remains unchanged but is no longer cited by the appendix. Any future authoritative simulation rerun must archive its own generated inputs, effective per-seed configurations, and run manifest rather than relying on this retrospective reconstruction.
