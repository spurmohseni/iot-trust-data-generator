# Shared Simulation Data Generator

Synthetic input generator for the Manuscript 3–5 trust experiments.

The generator produces two independent blocks:

1. **Device-level variables** — initial trust, latency, reliability, and signal strength, drawn jointly from a Gaussian copula with a fixed 4×4 dependence matrix and per-variable inverse-CDF marginal transforms.
2. **Infrastructure records** — Radio, MEC, WAN, and Cloud components drawn from independent uniform marginals, plus the deterministic device→component path mapping that makes vertical trust path-aware.

It is shared by Manuscript 3 (trust modeling), Manuscript 4 (adversary detection), and Manuscript 5 (real-time detection).

> **Source of record:** This package is a snapshot of the Manuscript #3 project workspace. The final data may change in the future; the source workspace is authoritative.
>
> **Companion package:** [`iot-hybrid-trust-simulation`](../iot-hybrid-trust-simulation) — the simulator that consumes these generated inputs.
>
> **Boundary:** this package only generates synthetic input data and generator diagnostics. It does not run the trust model or analyse simulation results; those are owned by the companion simulation package.
>
> **License:** MIT — see [LICENSE](./LICENSE).
>
> **Citation:** see [CITATION.cff](./CITATION.cff).

---

## 1. Package layout

```
iot-trust-data-generator/
├── src/                     # Generator code (self-contained; runnable from here)
│   ├── conf/                # Configuration profiles loaded at runtime
│   ├── simulation_data/     # Device, infrastructure, QoS, behaviour, service models
│   └── utils/
├── configs/                 # Human-facing copy of active profiles
├── data/
│   ├── examples/v10/        # Released example datasets (see §4)
│   ├── input_diagnostics/   # Distribution/dependence diagnostics
│   ├── generated/           # Generated input datasets (CSV, JSON, YAML; placeholder)
│   └── validation/          # Generator validation outputs (CSV, JSON, YAML; placeholder)
├── tools/
│   └── generate_example.py  # Materialises one seed's inputs
├── docs/                    # Generation methodology and analyses
├── README.md
├── requirements.txt
└── .gitignore
```

| Folder | Purpose |
|---|---|
| `src/` | Core generator code (simulation_data/, conf/, utils/) — runnable from here |
| `configs/` | Human-facing configuration profiles (manuscript3/4/5) |
| `src/conf/` | Runtime configuration profiles (loaded by code at runtime) |
| `data/examples/v10/` | Released example inputs (S1/S2/S3 seeds 1, 11, 21) |
| `data/input_diagnostics/` | Distribution/dependence diagnostics for the generated sample |
| `data/generated/` | Generated input datasets (CSV, JSON, YAML; placeholder) |
| `data/validation/` | Generator validation outputs and diagnostics (CSV, JSON, YAML; placeholder) |
| `docs/` | Generation methodology, validation reports, known issues |
| `tools/generate_example.py` | CLI to materialise one seed's inputs for inspection |

---

## 2. Requirements

- Python 3.11+ (tested on 3.12)
- `pip install -r requirements.txt`
- NumPy, pandas, SciPy, PyYAML

---

## 3. Generating a dataset

From this package's root:

```bash
python tools/generate_example.py --seed 21 --out data/examples/generated
```

This writes `generated_seed-21.json` containing the generator's base `device_data`, `infrastructure_data` (including `device_paths`), and the seed. Repeated runs of this tool with the same seed produce the same output.

This tool does not generate every scenario-specific field used by the simulator (for example, S3 behaviour profiles). Its output is therefore not a byte-for-byte reconstruction of the frozen scenario inputs in `data/examples/v10/`.

Direct API:

```python
from simulation_data.copula_data_generator import TrueCopulaDataGenerator
from simulation_data.infrastructure import InfrastructureDataGenerator

device_gen = TrueCopulaDataGenerator(config, seed=21)
devices = device_gen.generate_device_data(num_devices=1000)

infra_gen = InfrastructureDataGenerator(10, 3, 50, 15)      # mec, cloud, radio, wan
infrastructure = infra_gen.generate_infrastructure_with_paths(num_devices=1000)
```

---

## 4. Released example data

`data/examples/v10/` contains frozen scenario input snapshots for three selected released seeds:

| File | Scenario | Seed | Devices |
|---|---|---|---|
| `S1_seed-1_inputs.json` | HorizontalTrust | 1 | 1000 |
| `S2_seed-11_inputs.json` | VerticalTrust | 11 | 1000 |
| `S3_seed-21_inputs.json` | JointTrust | 21 | 1000 |

S1 carries no infrastructure block (healthy infrastructure); S2 and S3 carry all four component layers plus `device_paths`. These snapshots were materialized by the simulation workflow; the base generator CLI has not been verified to reproduce their scenario-specific fields or component values.

---

## 5. What the generator actually does

### Device-level copula
`TrueCopulaDataGenerator.generate_device_data` draws a standard multivariate normal with the hard-coded dependence matrix, maps to uniforms via the normal CDF, then to the target marginals by inverse CDF with clipping. The `copula_rank_correlation: 0.3` config field is **unused** — the 4×4 matrix is hard-coded.

### Infrastructure
`InfrastructureDataGenerator` emits independent uniform marginals per layer and then builds deterministic device→component bindings (`generate_infrastructure_with_paths`). The documented `copula_config` infrastructure entries are **not** used, so the realized infrastructure marginals are uniform and differ from the documented distributions.

### Behaviour
`behaviour_profile.py` assigns a latent behaviour class and decomposes each interaction into a **delivered** quality and an **attributable** quality. Only the attributable part is allowed to drive behavioural trust, so infrastructure degradation cannot leak into the horizontal channel.

---

## 6. Validation

Generated input datasets are stored under `data/generated/`. Generator validation outputs and diagnostics are stored under `data/validation/` and `data/input_diagnostics/` as CSV, JSON, and YAML. This package only generates inputs; it does not run the trust model or analyse simulation results. Simulation results and analysis are owned by the companion `iot-hybrid-trust-simulation` package. This README intentionally does not duplicate numerical results; use those files and the manuscript for authoritative values.

---

## 7. Known issues

1. **Infrastructure generator mismatch** — documented `copula_config` infrastructure parameters are not realized; uniform marginals are used.
2. **Copula rank-correlation field inert** — the scalar config value is unused; the matrix is hard-coded.
3. **Legacy lognormal argument-order bug** — in the unused `TrueCopulaDataGenerator.generate_infrastructure_data()`.
4. **`input_diagnostics.py` references the simulator** (`simulation_scenarios.vertical_only`) for its comparison report; it is optional and only needed when running the full diagnostics, not for generation.

The documentation directory also contains older planning and completion records. In particular, `docs/05-Input_Data_Validation_Strategy.md` describes assumed noise/precision values that have not been verified as implemented in this generator, and `docs/06-Implementation_Complete_Summary.md` is a historical cross-manuscript status report, not a current release checklist. Do not treat either as evidence for the v10 implementation without a source-level reconciliation.

---

## 8. Data availability

The generator code, its configuration, and three example datasets are included in this package. Generated input datasets are intended for `data/generated/`; generator validation outputs are intended for `data/validation/`. Those directories currently contain placeholders and will be populated with the final release data. This package does not contain simulation results or model analysis; those belong to the companion `iot-hybrid-trust-simulation` package. The base generator CLI is deterministic for repeated runs with the same seed; reproduction of the complete scenario snapshots requires the scenario-generation workflow. No external input dataset is required. The current package is small enough not to require Git LFS, but recheck repository size if additional full-size data are added.

**Publication status:** this directory is an initialized Git repository with a staged initial release (`LICENSE`, `CITATION.cff`, source, example data, and docs). No commit or remote push has been performed yet; commit and push after reviewing the release contents and adding the GitHub remote.

---

## 9. Contact

**Sajad Pourmohseni** — [Google Scholar](https://scholar.google.com/citations?user=sleVGE4AAAAJ&hl=en) · [ResearchGate](https://www.researchgate.net/profile/Sajad-Pourmohseni) · [LinkedIn](https://www.linkedin.com/in/spurmohseni/)  
**Ahmad Akbari Azirani**