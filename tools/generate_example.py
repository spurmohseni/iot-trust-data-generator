#!/usr/bin/env python3
"""
Generate one seed's synthetic input datasets for the IoT trust experiments.

Produces the same top-level structure consumed by the simulator:

    {
      "scenario": <scenario name>,
      "seed": <int>,
      "config_profile": "manuscript3",
      "device_data": [...],                 # copula device sample
      "infrastructure_data": {...} | None,  # component layers + device_paths (None for S1)
      "service_quality_data": {...}
    }

Examples
--------
    python tools/generate_example.py --scenario S3 --seed 21 --devices 1000
    python tools/generate_example.py --scenario all --seeds 1,11,21 --devices 1000

The generator is deterministic for a given (scenario, seed, device count) and
configuration profile. It does not run the trust model or analyse results; it
only produces synthetic inputs (and optional input diagnostics).
"""

import argparse
import json
import os
import sys
from datetime import datetime, timezone

import numpy as np

# Make the `src` package importable when invoked from the repo root.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from config import SimulationConfig  # noqa: E402
from simulation_data.copula_data_generator import TrueCopulaDataGenerator  # noqa: E402
from simulation_data.infrastructure import InfrastructureDataGenerator  # noqa: E402
from simulation_data.service_quality import ServiceQualityGenerator  # noqa: E402

# Scenario -> (infrastructure included?, healthy-infrastructure note)
SCENARIOS = {
    "S1": {"infrastructure": False, "note": "healthy infrastructure (no infrastructure block)"},
    "S2": {"infrastructure": True, "note": "infrastructure failures, normal devices"},
    "S3": {"infrastructure": True, "note": "combined device + infrastructure failures"},
}


def _infra_counts(config, num_devices):
    """Derive radio/WAN node counts from model_parameters.infrastructure_topology."""
    topo = config.model_cfg.get("infrastructure_topology", {})
    radio = topo.get("radio_nodes", {})
    wan = topo.get("wan_nodes", {})
    num_radio = max(int(num_devices / int(radio.get("divisor", 20))), int(radio.get("minimum", 5)))
    num_wan = max(int(num_devices / int(wan.get("divisor", 50))), int(wan.get("minimum", 2)))
    return num_radio, num_wan


def _jsonable(obj):
    """Recursively convert numpy types/arrays to plain JSON-serializable Python."""
    if isinstance(obj, dict):
        return {k: _jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_jsonable(v) for v in obj]
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        return float(obj)
    if isinstance(obj, (np.bool_,)):
        return bool(obj)
    return obj


def build_dataset(scenario, seed, num_devices, config_profile, config, include_infrastructure):
    """Generate the three input blocks for one (scenario, seed)."""
    device_gen = TrueCopulaDataGenerator(config, seed=seed)
    device_data = device_gen.generate_device_data(num_devices=num_devices)

    infra = None
    if include_infrastructure:
        num_radio, num_wan = _infra_counts(config, num_devices)
        infra_gen = InfrastructureDataGenerator(
            num_mec_servers=config.num_mec_servers,
            num_cloud_servers=config.num_cloud_servers,
            num_radio_nodes=num_radio,
            num_wan_nodes=num_wan,
        )
        infra = infra_gen.generate_infrastructure_with_paths(
            num_devices=num_devices, topology_aware=True, seed=seed
        )

    infra = _jsonable(infra) if infra is not None else None

    service_gen = ServiceQualityGenerator(config, num_devices)
    service_quality_data = _jsonable(service_gen.generate_base_service_quality())

    dataset = {
        "scenario": scenario,
        "seed": seed,
        "config_profile": config_profile,
        "device_data": device_data,
        "service_quality_data": service_quality_data,
    }
    if include_infrastructure:
        dataset["infrastructure_data"] = infra
    return dataset


def main():
    ap = argparse.ArgumentParser(description="Generate synthetic IoT trust input datasets.")
    ap.add_argument("--scenario", default="all", choices=["S1", "S2", "S3", "all"])
    ap.add_argument("--seeds", default="1", help="Comma-separated seeds (default: 1)")
    ap.add_argument("--devices", type=int, default=1000)
    ap.add_argument("--config-profile", default="manuscript3")
    ap.add_argument("--deployment-profile", default="balanced")
    ap.add_argument("--optimization-mode", default="full",
                    choices=["full", "realistic", "quick", "ultra_quick"])
    ap.add_argument("--out", default=os.path.join("data", "examples", "generated"))
    ap.add_argument("--topology-aware", action="store_true", default=True)
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    config = SimulationConfig(
        optimization_mode=args.optimization_mode,
        deployment_profile=args.deployment_profile,
    )

    if args.scenario == "all":
        pairs = [(s, int(x)) for s in ("S1", "S2", "S3")
                 for x in args.seeds.split(",")]
    else:
        pairs = [(args.scenario, int(x)) for x in args.seeds.split(",")]

    manifest = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "config_profile": args.config_profile,
        "deployment_profile": args.deployment_profile,
        "optimization_mode": args.optimization_mode,
        "num_devices": args.devices,
        "topology_aware": args.topology_aware,
        "files": [],
    }

    for scenario, seed in pairs:
        info = SCENARIOS.get(scenario, {"infrastructure": True, "note": ""})
        dataset = build_dataset(
            scenario, seed, args.devices, args.config_profile, config, info["infrastructure"]
        )
        fname = f"{scenario}_seed-{seed}_inputs.json"
        fpath = os.path.join(args.out, fname)
        with open(fpath, "w", encoding="utf-8") as f:
            json.dump(dataset, f)
        manifest["files"].append({
            "file": fname,
            "scenario": scenario,
            "seed": seed,
            "infrastructure_included": info["infrastructure"],
            "note": info["note"],
        })
        print(f"wrote {fpath}  (scenario={scenario}, seed={seed}, devices={len(dataset['device_data'])})")

    man_path = os.path.join(args.out, "generate_example_manifest.json")
    with open(man_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(f"manifest: {man_path}")


if __name__ == "__main__":
    main()