import os
import json
import logging
from pathlib import Path

# Optional YAML support for external configuration
try:
    import yaml
except ImportError:  # pragma: no cover - handled gracefully at runtime
    yaml = None

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('config')


def _config_dir() -> Path:
    """Directory holding the YAML profiles.

    The package ships its own copy under ``configs/`` at the repository root;
    when ``config.py`` lives inside ``src/`` we resolve profiles from the
    repository root ``configs/`` first, falling back to the local directory.
    """
    here = Path(__file__).resolve().parent
    candidates = [here.parent / "configs", here]
    for c in candidates:
        if (c / "deployment_config.yaml").exists():
            return c
    return here


def _load_yaml_file(filename: str) -> dict:
    """Load a YAML file from the configuration directory (see ``_config_dir``)."""
    if yaml is None:
        raise RuntimeError(
            f"PyYAML is required to load configuration '{filename}'. "
            f"Install it via requirements.txt."
        )
    path = _config_dir() / filename
    if not path.exists():
        raise FileNotFoundError(f"Required configuration file not found: {path}")
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict):
        raise ValueError(f"Configuration in '{filename}' must be a YAML mapping.")
    return data


def load_deployment_config(profile: str = "balanced", preset: str | None = None):
    """
    Load Tier 1 (deployment) parameters.

    Priority:
      1) YAML presets (deployment_presets.yaml) when `preset` is given
      2) YAML deployment config (deployment_config.yaml)
      3) Legacy JSON files (deployment_config.presets.json / deployment_config.json)
      4) Built‑in safe defaults
    """
    # 1) Preset from YAML (preferred)
    if preset:
        presets_yaml = _load_yaml_file("deployment_presets.yaml")
        if isinstance(presets_yaml, dict):
            presets = presets_yaml.get("presets", {})
            if preset in presets:
                return presets[preset].get("parameters", {})

    # 2) Profile from YAML deployment_config.yaml (Tier 1)
    deployment_yaml = _load_yaml_file("deployment_config.yaml")
    params = deployment_yaml.get("parameters")
    if not isinstance(params, dict):
        raise ValueError("deployment_config.yaml must contain a top-level 'parameters' mapping.")
    return params


def get_scenario_override(scenario_name: str):
    """
    Get scenario-specific Tier 1 overrides.

    Priority:
      1) deployment_config.yaml
      2) legacy deployment_config.json
    """
    # YAML first
    deployment_yaml = _load_yaml_file("deployment_config.yaml")
    overrides = deployment_yaml.get("scenario_overrides", {})
    if not isinstance(overrides, dict):
        return {}
    return overrides.get(scenario_name, {})

class SimulationConfig:
    """Centralized configuration for the IoT Trust Simulation with hierarchical parameter management."""
    
    def __init__(self, quick_mode=False, deployment_profile='balanced', preset=None, optimization_mode=None):
        """
        Initializes the configuration based on the selected mode.
        
        Args:
            quick_mode: Use quick mode settings (fewer devices/steps) - deprecated, use optimization_mode
            deployment_profile: Tier 1 parameter profile name
            preset: Optional preset name to override profile
            optimization_mode: 'ultra_quick', 'quick', 'realistic', or None (full). Overrides quick_mode if provided.
        """
        # Support both old quick_mode boolean and new optimization_mode string
        if optimization_mode is None:
            optimization_mode = "quick" if quick_mode else "full"
        self.quick_mode = optimization_mode in ["quick", "ultra_quick", "realistic"]
        self.optimization_mode = optimization_mode

        # Load Tier 1, Tier 2, and Tier 3 YAML configurations
        self.deployment_params = load_deployment_config(deployment_profile, preset)
        self.research_cfg = _load_yaml_file("research_parameters.yaml")
        self.model_cfg = _load_yaml_file("model_parameters.yaml")

        # Simulation mode (full vs quick vs ultra_quick) is defined in model_parameters.yaml
        sim_modes = self.model_cfg.get("simulation_modes", {})
        mode_key = optimization_mode if optimization_mode in sim_modes else ("quick" if self.quick_mode else "full")
        if mode_key not in sim_modes:
            raise KeyError(f"'simulation_modes.{mode_key}' not found in model_parameters.yaml")
        settings = sim_modes[mode_key]

        mode_display = mode_key.upper().replace("_", " ")
        logger.info("%s MODE CONFIGURATION LOADED", mode_display)

        # General settings
        self.num_devices = settings["num_devices"]
        self.num_time_steps = settings["num_time_steps"]

        # Adversarial settings (Tier 1 overrides structural default)
        self.adversary_ratio = self.deployment_params.get(
            "adversary_ratio", settings.get("adversary_ratio")
        )

        # Malfunctioning device settings (Tier 2 - Research)
        malfunction_config = self.get_malfunctioning_device_config()
        self.malfunctioning_ratio = malfunction_config.get("malfunctioning_ratio")

        # Infrastructure settings (Tier 3 - Fixed Model)
        self.num_mec_servers = settings["num_mec_servers"]
        self.num_cloud_servers = settings["num_cloud_servers"]
        self.num_wan_networks = settings["num_wan_networks"]

        # Trust computation parameters (from Tier 1)
        self.trust_threshold = self.deployment_params.get("trust_threshold")
        self.quarantine_threshold = 3

        # Attack simulation parameters (Tier 2 - Research)
        attack_period = self.research_cfg.get("attack_period", {})
        self.attack_start_percentage = attack_period["start_percentage"]
        self.attack_end_percentage = attack_period["end_percentage"]
        
        # Sophisticated Attack Parameters (Tier 2 - Research)
        self.sophisticated_attack_config = self.get_sophisticated_attack_config()
        
        # Trust Initialization Parameters (Tier 2 - Research)
        self.trust_initialization_config = self.get_trust_initialization_config()
        
        # Detection Algorithm Parameters (Tier 2 - Research)
        self.detection_algorithm_config = self.get_detection_algorithm_config()
        
        # Real-time defense parameters (Tier 2 - Research)
        self.real_time_defense_config = self.get_real_time_defense_config()
        
        # Scenario-specific configurations (Tier 2 - Research)
        self.adversarial_scenario_config = self.get_adversarial_scenario_config()
        self.joint_trust_scenario_config = self.get_joint_trust_scenario_config()
        self.malfunctioning_device_config = malfunction_config
        
        # Copula-based data synthesis parameters (Tier 3 - Fixed Model)
        self.copula_config = self.get_copula_config()
        
        # Logging configuration
        self.log_level = logging.DEBUG if os.environ.get('VERBOSE', '0') == '1' else logging.INFO
        
        logger.info(f"Configuration: {self.num_devices} devices, {self.num_time_steps} time steps, {self.adversary_ratio:.1%} adversary ratio")
        logger.info(f"Deployment profile: {deployment_profile}")
    
    def get_deployment_params(self):
        """Tier 1: User-facing deployment parameters"""
        return self.deployment_params.copy()
    
    def get_research_params(self):
        """Tier 2: Research/experimentation parameters"""
        return {
            'detection_weights': self.detection_algorithm_config.get('detection_weights', {}),
            'attack_config': self.sophisticated_attack_config,
            'trust_init': self.trust_initialization_config,
            'attack_period': {
                'start_percentage': self.attack_start_percentage,
                'end_percentage': self.attack_end_percentage
            }
        }
    
    def get_model_params(self):
        """Tier 3: Fixed model parameters (documented, not tunable)"""
        return {
            'copula_config': self.copula_config,
            'infrastructure': {
                'num_mec_servers': self.num_mec_servers,
                'num_cloud_servers': self.num_cloud_servers,
                'num_wan_networks': self.num_wan_networks
            }
        }
    
    def get_scenario_params(self, scenario_name):
        """Get parameters with scenario-specific overrides"""
        base_params = self.deployment_params.copy()
        overrides = get_scenario_override(scenario_name)
        base_params.update(overrides)
        return base_params

    def get_quick_mode_settings(self):
        """Returns the configuration for quick mode (from model_parameters.yaml)."""
        return self.model_cfg["simulation_modes"]["quick"]
    
    def get_full_mode_settings(self):
        """Returns the configuration for full mode (from model_parameters.yaml)."""
        return self.model_cfg["simulation_modes"]["full"]
    
    def get_attack_period(self):
        """Get attack start and end time steps."""
        attack_start_step = int(self.num_time_steps * self.attack_start_percentage)
        attack_end_step = int(self.num_time_steps * self.attack_end_percentage)
        return attack_start_step, attack_end_step
    
    def get_copula_config(self):
        """Returns comprehensive copula-based data synthesis configuration."""
        cfg = self.model_cfg.get("copula_config", {}).copy()
        # Ensure sample size matches the current simulation size
        cfg["copula_sample_size"] = self.num_devices
        return cfg
    
    def get_real_time_defense_config(self):
        """Returns configuration for real-time manipulation and collusion detection (Tier 2: Research)."""
        return self.research_cfg["real_time_defense"]
    
    def get_adversarial_scenario_config(self):
        """Returns configuration for S4 adversarial scenario (Tier 2: Research)."""
        return self.research_cfg["adversarial_scenario"]
    
    def get_joint_trust_scenario_config(self):
        """Returns configuration for S3 joint trust scenario (Tier 2: Research)."""
        return self.research_cfg["joint_trust_scenario"]
    
    def to_dict(self):
        """Convert configuration to dictionary for easy access."""
        return {
            'num_devices': self.num_devices,
            'num_time_steps': self.num_time_steps,
            'adversary_ratio': self.adversary_ratio,
            'num_mec_servers': self.num_mec_servers,
            'num_cloud_servers': self.num_cloud_servers,
            'num_wan_networks': self.num_wan_networks,
            'trust_threshold': self.trust_threshold,
            'quarantine_threshold': self.quarantine_threshold,
            'quick_mode': self.quick_mode,
            'sophisticated_attack_config': self.sophisticated_attack_config,
            'trust_initialization_config': self.trust_initialization_config,
            'detection_algorithm_config': self.detection_algorithm_config,
            'copula_config': self.copula_config
        }
    
    def get_sophisticated_attack_config(self):
        """Returns configuration for sophisticated attack implementations (Tier 2: Research)."""
        # Get attack_intensity from Tier 1 (deployment) if available
        attack_intensity = self.deployment_params.get("attack_intensity", 0.012)

        cfg = self.research_cfg["sophisticated_attack"].copy()
        # Ensure Tier 1 override for base intensity is respected
        cfg.setdefault("base_attack_intensity", max(attack_intensity, 0.015))
        cfg.setdefault("attack_intensity", max(attack_intensity, 0.015))
        return cfg
    
    def get_trust_initialization_config(self):
        """Returns configuration for trust initialization parameters (Tier 2: Research)."""
        return self.research_cfg["trust_initialization"]
    
    def get_detection_algorithm_config(self):
        """Returns configuration for detection algorithm parameters (Tier 2: Research)."""
        # Get target_detection_rate from Tier 1 (deployment) if available
        target_detection_rate = self.deployment_params.get("target_detection_rate", 0.05)

        cfg = self.research_cfg["detection_algorithm"].copy()
        # Always respect Tier 1 target_detection_rate if not explicitly overridden
        cfg.setdefault("target_detection_rate", target_detection_rate)
        return cfg
    
    def get_malfunctioning_device_config(self):
        """Returns configuration for malfunctioning devices (Tier 2: Research).

        Malfunctioning devices exhibit non-strategic QoS degradation:
        - Random failures (no coordination)
        - Service quality degradation (latency, availability, throughput)
        - Natural failure modes (no strategic targeting)
        - Unpredictable variance (vs. controlled variance in malware)
        """
        return self.research_cfg["malfunctioning_devices"]

# No global configuration instance. It will be created where needed.