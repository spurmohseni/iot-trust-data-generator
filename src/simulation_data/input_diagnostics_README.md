# input_diagnostics

`input_diagnostics.py` generates S2 input data (device workload/infrastructure features, service-quality/requests) and diagnostic diagrams. It is a **simulation-side** diagnostic: it imports `VerticalOnlySimulation` (simulation repo) and `SimulationConfig` with `config_profile` (simulation config). Run it with both the simulation repo and this data-generator repo on `PYTHONPATH`, e.g.:

```
PYTHONPATH=<simulation-repo>/src:<this-repo>/src python input_diagnostics.py --seed 30 \
  --data-dir <out>/data --image-dir <out>/figures
```

A numpy JSON-serialization default was added so `s2_infrastructure_inputs.json` writes correctly.
