# Data Generation Audit Report — Stage 2A

**Date**: 2026-10-26  
**Manuscript**: Manuscript #3 (Hybrid Horizontal–Vertical Trust Modeling)  
**Scope**: Full audit of the copula-based synthetic data generator, configuration, and simulation outputs against the compiled manuscript (main7.pdf, 28 pages).  
**Source Artifacts**:
- Generator: `D:\Manuscript_Publication\Manuscript3_HV_TrustModeling\code\simulation_data\copula_data_generator.py`
- Config: `D:\Manuscript_Publication\Manuscript3_HV_TrustModeling\code\model_parameters.yaml`
- Scenario code: `simulation_scenarios/{horizontal_only,vertical_only,joint_trust}.py`
- Results: `D:\Manuscript_Publication\Manuscript3_HV_TrustModeling\data\results\{S1,S2,S3}_*/`
- Aggregated tables: `.../tables/summary_S{1,2,3}.csv`, `macros_S{1,2,3,4}.tex`

---

## 1. Copula Correlation Structure

### 1.1 Latent Gaussian Correlation Matrix (Hard-coded)

The generator uses a **fixed pairwise 4×4 matrix** in `_create_correlation_matrix()`, not the scalar `copula_rank_correlation: 0.3` from config.

| Variable Pair | Latent ρg (hard-coded) | Config Scalar |
|---------------|------------------------|---------------|
| trust × latency | −0.40 | — |
| trust × reliability | +0.60 | — |
| trust × signal_strength | +0.50 | — |
| latency × reliability | −0.30 | — |
| latency × signal_strength | −0.20 | — |
| reliability × signal_strength | +0.40 | — |

**Finding**: The config scalar (0.3) is **unused** for device-level dependence; the pairwise matrix above is the actual generator target.

### 1.2 Implied Spearman Correlations

For a Gaussian copula: ρs = 6/π · arcsin(ρg/2)

| Variable Pair | Latent ρg | Implied Spearman ρs |
|---------------|-----------|---------------------|
| trust × latency | −0.400 | −0.385 |
| trust × reliability | +0.600 | +0.582 |
| trust × signal_strength | +0.500 | +0.483 |
| latency × reliability | −0.300 | −0.288 |
| latency × signal_strength | −0.200 | −0.191 |
| reliability × signal_strength | +0.400 | +0.385 |

### 1.3 Observed vs Implied (n=1000 validation sample)

| Variable Pair | Implied ρs | Observed ρ̂s | Residual (ρ̂s − ρs) |
|---------------|------------|--------------|---------------------|
| trust × latency | −0.385 | −0.359 | +0.025 |
| trust × reliability | +0.582 | +0.547 | −0.035 |
| trust × signal_strength | +0.483 | +0.445 | −0.038 |
| latency × reliability | −0.288 | −0.243 | +0.044 |
| latency × signal_strength | −0.191 | −0.192 | −0.000 |
| reliability × signal_strength | +0.385 | +0.377 | −0.008 |

**Max |residual| = 0.044** (latency × reliability)

**Manuscript Impact**: Table II currently compares latent ρg directly to observed ρ̂s (max deviation 0.043). Must rebuild with implied ρs as the correct target.

---

## 2. Marginal Distributions & Clipping Effects

### 2.1 Target Marginals (from config)

| Variable | Distribution | Parameters | Clip Bounds |
|----------|--------------|------------|-------------|
| trust | Beta(2,1) | α=2, β=1 | [0.3, 0.9] |
| latency | LogNormal | μ=3.5, σ=0.8 | [10, 200] ms |
| reliability | Normal | μ=0.8, σ=0.1 | [0.5, 1.0] |
| signal_strength | Normal | μ=−70, σ=10 | [−90, −40] dBm |

### 2.2 KS Tests Against Unclipped Targets (n=1000)

| Variable | KS D | p-value | Status |
|----------|------|---------|--------|
| trust | 0.035 | 0.163 | Not rejected |
| **latency** | 0.067 | **0.0002** | **Rejected** |
| reliability | 0.028 | 0.411 | Not rejected |
| signal_strength | 0.023 | 0.670 | Not rejected |

### 2.3 Clipping Boundary Mass

| Variable | Lower Bound Mass | Upper Bound Mass | Total |
|----------|------------------|------------------|-------|
| trust | 0 (0.0%) | 0 (0.0%) | 0% |
| **latency** | **65 (6.5%)** | **19 (1.9%)** | **8.4%** |
| **reliability** | 0 (0.0%) | **24 (2.4%)** | **2.4%** |
| **signal_strength** | **22 (2.2%)** | 2 (0.2%) | **2.4%** |

**Finding**: Latency, reliability, and signal_strength show boundary pile-up from hard clipping. KS rejections are attributable to clipping, not copula misspecification.

**Manuscript Impact**: 
- Claim "verified marginal statistics" overstates evidence
- Must rename subsection to "Marginal fit and clipping effects"
- Report KS outcomes candidly; explain clipping as known artifact

---

## 3. Infrastructure Generator Mismatch

**Finding**: `InfrastructureDataGenerator.generate_infrastructure_data()` (infrastructure.py:41-79) uses **independent uniform marginals** for all infrastructure entities:

```python
# MEC servers
'cpu_utilization': np.random.uniform(0.4, 0.8)
'success_rate': np.random.uniform(0.8, 0.95)
'trust_level': np.random.uniform(0.6, 0.9)
```

**Config documents copula marginals for infrastructure** (mec_processing, cloud_processing, cloud_reliability, radio_bandwidth, signal_to_noise, wan_trust, wan_latency) but these are **not used** by the generator.

**Manuscript Impact**: 
- Section V-B claims infrastructure uses copula-based synthesis — **false**
- Either re-implement infrastructure generator to match documented marginals (full re-run) or update documentation to match actual uniform marginals

---

## 4. S2/S3 Vertical Trust Discrepancy

### 4.1 Device-Level Vertical Trust Response to Pulses

| Scenario | Baseline (t=20) | Pulse 1 (25-30) | Pulse 2 (50-56) | Pulse 3 (70-76) | Post (t=99) |
|----------|-----------------|-----------------|-----------------|-----------------|-------------|
| **S2 (VerticalOnly)** | 0.544 | **+0.9%** (0.552) | **+2.7%** (0.562) | **+3.1%** (0.563) | 0.565 |
| **S3 (JointTrust)** | 0.654 | **−9.6%** (0.603) | **−10.9%** (0.582) | **−11.2%** (0.580) | 0.606 |

### 4.2 Root Cause

**S2** (`vertical_only.py`): Calls `VerticalTrustEvolution.compute_device_trust_step()` — **no infrastructure degradation penalty**.

**S3** (`joint_trust.py`): Calls `compute_vertical_trust_step_s3()` which applies:
```python
infra_penalty = degradation_rate * (1 - exp(-(t - degradation_start_step) / decay_factor))
# degradation_rate=0.05, degradation_start_step=25, decay_factor=20
current_vertical_trust -= infra_penalty
```

The `joint_trust_scenario_config.failure_schedule` defines 8 explicit component failures across 3 pulses (steps 25-30, 50-55, 70-75).

### 4.3 Manuscript Impact

- Current claim: "device-average trust dips shortly after upstream failures" — supported by S3, **not S2**
- Must add explicit limitation: "device-level vertical trust response observed in JointTrust scenario; VerticalTrust-only scenario requires further investigation"
- S2 summary table shows `vertical_trust_drop_pct: 0.000` (30-seed aggregate confirms no drop)

---

## 5. JointTrust Class Separation

### 5.1 Component Separations (30/31-seed aggregates)

| Scenario | Normal Mean | Malfunctioning Mean | Separation |
|----------|-------------|---------------------|------------|
| S1 (Horizontal) | 0.5262 | 0.0338 | **0.4924** |
| S2 (Vertical) | 0.5629 | 0.5642 | **−0.0013** |

### 5.2 Fusion Weights (31-seed S3)

- Horizontal weight: **0.7667**
- Vertical weight: **0.2333**

### 5.3 Correct Joint Separation

```
Joint separation = 0.7667 × 0.4924 + 0.2333 × (−0.0013) = 0.3772
```

**Manuscript reports**: `0.47 (extrap.)` — **incorrect extrapolation**

**Manuscript Impact**: Replace Table VI value with **0.38** (rounded) and show calculation.

---

## 6. Adversary Trust Values

### 6.1 S1 (HorizontalTrust) — 30-seed Aggregate

| Class | Count | Mean Trust |
|-------|-------|------------|
| normal | 890 | 0.5487 |
| malfunctioning | 100 | 0.0250 |
| **adversary** | **10** | **0.0107** |

### 6.2 S3 (JointTrust) — Different adversary detection format

S3 `adversary_detection.csv` has no `device_class` column; uses anomaly scores and ground-truth labels.

**Manuscript Impact**: 
- Adversary trust 0.312 (from single archived run) **not representative**
- Label S1 adversary trust (0.011) as auxiliary observation only
- Scope statement "adversary detection out of scope" must align with reported output

---

## 7. Threshold Definitions

| Threshold | Value | Purpose | Location |
|-----------|-------|---------|----------|
| **τ_decision** | **0.3** | CRF label boundary (trust < 0.3 → malfunctioning) | `config.trust_threshold` |
| **τ_reliable** | **0.65** | Observed trajectory floor for normal devices (descriptive) | Manuscript text |

**Finding**: Manuscript conflates these. Normal joint trust = 0.779 [0.775, 0.781]; malfunctioning = 0.399 [0.393, 0.405]. Malfunctioning devices are **above τ_decision but below τ_reliable**.

**Manuscript Impact**: Define both explicitly; never use "above threshold" without qualification.

---

## 8. Reproducibility Claims

### 8.1 Current Text (V-B)
> "The generator is seeded, so a run is reproducible from its seed alone."

### 8.2 Actual State
- Code + config + dependency environment + recorded seeds → **internal repeatability** (authors)
- **Code and data not publicly released** → **no independent reproducibility** (readers)

### 8.3 Manuscript Impact (V-D)
Replace with:
> "The reported runs are internally repeatable using the versioned simulator, configuration, dependency environment, and recorded random seeds. Because the source code and generated data are not yet publicly available, independent reproduction by readers is not currently possible; public release with a persistent identifier remains outstanding."

---

## 9. Summary of Required Manuscript Changes

| Section | Change | Verified Value |
|---------|--------|----------------|
| **Table II (V-B)** | Rebuild: Latent ρg, Implied ρs, Observed ρ̂s, Residual columns | Max |residual| = 0.044 |
| **V-C Marginal** | Rename "Marginal fit and clipping effects"; report KS p-values candidly | Latency p=0.0002, Reliability p=0.41, Signal p=0.67 |
| **V-D Reproducibility** | Internal-repeatability vs independent-reproducibility distinction | — |
| **Table VI** | Remove 0.47 (extrap.); report Joint class separation = **0.38** | 0.3772 |
| **Thresholds** | Define τ_decision=0.3, τ_reliable=0.65; qualify all usage | — |
| **Adversary (S1)** | Label adversary trust (0.011) as auxiliary output | 0.0107 |
| **S2/S3 Limitation** | Explicit limitation on vertical trust discrepancy | — |
| **Abstract** | "dependence structure validated against copula-implied targets; marginal fit assessed with clipping effects reported" | — |
| **Related Work (II-D)** | Harmonize gap language with verified specific decomposition | — |
| **Infrastructure Generator** | Decision: (a) re-implement + re-run, or (b) re-document as uniform marginals | — |

---

## 10. Open Decision: Infrastructure Generator Alignment

| Option | Description | Re-run Required |
|--------|-------------|-----------------|
| **(a) Re-implement** | Modify `InfrastructureDataGenerator` to use documented copula marginals (mec_processing, cloud_processing, cloud_reliability, etc.) | **Yes** — full 30/31-seed re-run for S2, S3 |
| **(b) Re-document** | Update Section V-B and config documentation to state infrastructure uses independent uniform marginals; keep current results | **No** |

**Recommendation**: Option (b) for immediate manuscript correction; Option (a) as future work with separate publication.

---

## 11. Files Modified in This Audit

- `analysis/stage2a/stage2a_validation.py` — correlation, marginal, KS validation
- `analysis/stage2a/stage2a_s2s3_analysis.py` — S2/S3 pulse response, class separation, adversary trace
- `analysis/stage2a/check_s1_data.py` — S1 trust evolution, adversary detection
- `analysis/stage2a/check_s3_data.py` — S3 trust evolution, summary tables

---

*End of Data Generation Audit Report*