# iot-trust-data-generator — Execution Guide

## Quick Start

```bash
cd iot-trust-data-generator
python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
python tools/generate_example.py --seed 21 --out data/examples/generated
```

## Structure

- `src/conf/` — Runtime configuration profiles (manuscript3)
- `configs/` — Human-facing configuration copy
- `src/simulation_data/` — Generator modules
- `data/examples/v10/` — Released example datasets (S1 seed 1, S2 seed 11, S3 seed 21)
- `data/input_diagnostics/` — Distribution/dependence diagnostics
- `tools/generate_example.py` — CLI to materialise one seed's inputs

## API Usage

```python
from simulation_data.copula_data_generator import TrueCopulaDataGenerator
from simulation_data.infrastructure import InfrastructureDataGenerator

device_gen = TrueCopulaDataGenerator(config, seed=21)
devices = device_gen.generate_device_data(num_devices=1000)

infra_gen = InfrastructureDataGenerator(10, 3, 50, 15)
infrastructure = infra_gen.generate_infrastructure_with_paths(num_devices=1000)
```