# Diagram Generation Guide: Manuscript-Specific Filtering

**Date:** 2025-12-17  
**Purpose:** Guide for generating filtered figures for different manuscripts  
**Status:** Complete Guide

---

## Overview

This guide explains how to generate manuscript-specific filtered figures using the `manuscript_filter` parameter. The filtering system allows you to generate figures that show only device types relevant to each manuscript's contribution.

---

## Quick Start

### Generate Filtered Figures for Manuscript #1

To generate figures showing only normal and malfunctioning devices (for Manuscript #1):

```python
from visualization.generate_aggregated_images import generate_s1_aggregated_images, generate_s3_aggregated_images

# Generate S1 figures with Manuscript #1 filter
generate_s1_aggregated_images('22.09.04-final', 9001, 30, manuscript_filter='m1')

# Generate S3 figures with Manuscript #1 filter
generate_s3_aggregated_images('22.09.04-final', 9001, 30, manuscript_filter='m1')
```

### Using the Main Script

Edit `run_all_scenarios_custom.py`:

```python
# In the CONFIGURATION SECTION:
MANUSCRIPT_FILTER = 'm1'  # For Manuscript #1 filtered figures
GENERATE_IMAGES_ONLY = True  # To generate images from existing data
VERSION_TAG = "22.09.04-final"  # Your version tag
```

Then run:
```bash
python run_all_scenarios_custom.py
```

---

## Filter Options

### `manuscript_filter='m1'` (Manuscript #1: Trust Computation)

**Effect:**
- Shows only **normal** and **malfunctioning** devices in figures
- Filters out (does not display) adversarial devices
- Generated files: `trust_evolution_m1.png`, `trust_correlation_m1.png`

**Use Case:** 
- Manuscript #1 focuses on trust computation
- Adversary detection is outside scope
- Figures should align with manuscript scope

**Example:**
```python
# Generate filtered S1 figures
generate_s1_aggregated_images('22.09.04-final', 9001, 30, manuscript_filter='m1')
```

### `manuscript_filter='m2'` (Manuscript #2: Adversary Detection)

**Effect:**
- Shows **all device types** (normal, malfunctioning, adversarial, attack victims)
- No filtering applied
- Generated files: `trust_evolution.png`, `trust_correlation.png` (standard names)

**Use Case:**
- Manuscript #2 focuses on detection
- All device types are relevant to detection evaluation
- Trust computation is treated as foundation (not filtered)

**Example:**
```python
# Generate standard S4 figures (all types shown)
generate_s4_aggregated_images('22.09.04-final', 9001, 30)  # No filter needed
```

### `manuscript_filter='m3'` (Manuscript #3: Real-Time Defense)

**Effect:**
- Shows **all device types** (normal, malfunctioning, adversarial)
- No filtering applied
- Generated files: `trust_evolution.png`, `trust_correlation.png` (standard names)

**Use Case:**
- Manuscript #3 focuses on defense
- All device types are relevant to defense evaluation
- Trust and detection are treated as foundations (not filtered)

**Example:**
```python
# Generate standard S4 figures (all types shown)
generate_s4_aggregated_images('22.09.04-final', 9001, 30)  # No filter needed
```

### `manuscript_filter=None` (Default: No Filtering)

**Effect:**
- Shows **all device types** (default behavior)
- Backward compatible with existing code
- Generated files: `trust_evolution.png`, `trust_correlation.png` (standard names)

**Use Case:**
- Default behavior for backward compatibility
- Use when filtering is not needed

---

## Affected Figures

### Figures Affected by Filtering (S1, S3)

The following figures are affected by `manuscript_filter='m1'`:

1. **`trust_evolution.png`** → **`trust_evolution_m1.png`**
   - Filters out adversarial device trajectories
   - Shows only normal and malfunctioning devices
   - Updated title: "Manuscript #1: Normal+Malfunctioning Only"

2. **`trust_correlation.png`** → **`trust_correlation_m1.png`**
   - Filters out adversarial devices from correlation matrix
   - Shows only normal and malfunctioning devices
   - Updated title: "Manuscript #1 Filter"

### Figures NOT Affected by Filtering

The following figures are **not** affected by filtering (always show all types):

- `malfunction_triage_panel.png` (only normal and malfunctioning by design)
- `trust_network.png` (shows all types but focuses on trust relationships)
- Detection-related figures (not generated for Manuscript #1)

---

## Implementation Details

### Code Location

Filtering logic is implemented in:
- `visualization/trust_plots.py`: `plot_trust_evolution()`, `plot_trust_correlation()`
- `simulation_scenarios/horizontal_only.py`: `generate_visualizations()`, `plot_trust_evolution()`, `plot_trust_correlation()`
- `simulation_scenarios/joint_trust.py`: `generate_visualizations()` (for joint trust evolution)
- `visualization/generate_aggregated_images.py`: `generate_s1_aggregated_images()`, `generate_s3_aggregated_images()`

### Filtering Logic

```python
# In visualization/trust_plots.py
if manuscript_filter == 'm1':
    show_adversaries = False  # Filter out adversarial devices
    logger.info("Manuscript #1 filter applied: showing only normal and malfunctioning devices")
elif manuscript_filter in ['m2', 'm3']:
    show_adversaries = True  # Show all types
# If manuscript_filter is None, default behavior (show all types)
```

### File Naming

When `manuscript_filter='m1'`:
- `trust_evolution.png` → `trust_evolution_m1.png`
- `trust_correlation.png` → `trust_correlation_m1.png`

When `manuscript_filter` is `None`, `'m2'`, or `'m3'`:
- Standard filenames: `trust_evolution.png`, `trust_correlation.png`

---

## Best Practices

### 1. Generate Filtered Figures for Manuscript #1

**Before generating figures:**
1. Ensure you have existing seed JSON files with the desired version tag
2. Set `MANUSCRIPT_FILTER = 'm1'` in `run_all_scenarios_custom.py`
3. Set `GENERATE_IMAGES_ONLY = True` to use existing data
4. Run the script

**After generating:**
1. Verify filtered figures are created: `trust_evolution_m1.png`, `trust_correlation_m1.png`
2. Check that only normal and malfunctioning devices are shown
3. Update LaTeX figure references to use `_m1` variants

### 2. Maintain Both Variants

**Recommended approach:**
- Keep both filtered (`_m1`) and unfiltered (standard) variants
- Use filtered variants in Manuscript #1 LaTeX
- Use standard variants in Manuscripts #2 and #3 LaTeX

**File organization:**
```
docs/images/S1_HorizontalOnly/
  ├── trust_evolution.png          # Standard (all types)
  ├── trust_evolution_m1.png        # Filtered (normal+malfunctioning only)
  ├── trust_correlation.png         # Standard (all types)
  └── trust_correlation_m1.png     # Filtered (normal+malfunctioning only)
```

### 3. Version Control

**When to generate filtered figures:**
- Before finalizing Manuscript #1
- When updating figures for manuscript submission
- When regenerating figures after code changes

**Version tags:**
- Use consistent version tags across all manuscripts
- Document which version tag was used for each manuscript

---

## Troubleshooting

### Issue: Filtered figures not generated

**Solution:**
1. Check that `manuscript_filter='m1'` is passed correctly
2. Verify that filtering logic is implemented in plotting functions
3. Check log output for "Manuscript #1 filter applied" messages

### Issue: Adversarial devices still shown in filtered figures

**Solution:**
1. Verify `manuscript_filter='m1'` is set correctly
2. Check that filtering logic checks `show_adversaries` flag
3. Ensure plotting code respects the flag

### Issue: Wrong filenames generated

**Solution:**
1. Check that filename logic uses `manuscript_filter` parameter
2. Verify output filename construction in plotting functions
3. Check log output for generated filenames

---

## Examples

### Example 1: Generate All Filtered Figures for Manuscript #1

```python
from visualization.generate_aggregated_images import (
    generate_s1_aggregated_images,
    generate_s3_aggregated_images
)

version_tag = '22.09.04-final'
seed_start = 9001
total_seeds = 30

# Generate S1 filtered figures
generate_s1_aggregated_images(version_tag, seed_start, total_seeds, manuscript_filter='m1')

# Generate S3 filtered figures
generate_s3_aggregated_images(version_tag, seed_start, total_seeds, manuscript_filter='m1')
```

### Example 2: Generate Standard Figures (No Filtering)

```python
from visualization.generate_aggregated_images import (
    generate_s1_aggregated_images,
    generate_s3_aggregated_images,
    generate_s4_aggregated_images
)

version_tag = '22.09.04-final'
seed_start = 9001
total_seeds = 30

# Generate standard figures (all types shown)
generate_s1_aggregated_images(version_tag, seed_start, total_seeds)  # No filter
generate_s3_aggregated_images(version_tag, seed_start, total_seeds)  # No filter
generate_s4_aggregated_images(version_tag, seed_start, total_seeds)  # No filter
```

### Example 3: Using Configuration File

Edit `run_all_scenarios_custom.py`:

```python
# CONFIGURATION SECTION
VERSION_TAG = "22.09.04-final"
MANUSCRIPT_FILTER = 'm1'  # For Manuscript #1 filtered figures
GENERATE_IMAGES_ONLY = True  # Use existing data
```

Then run:
```bash
python run_all_scenarios_custom.py
```

---

## Related Documentation

- **Standard Taxonomy**: `Project-Chronicle/separation/diagram_issues/STANDARD_DEVICE_TYPE_TAXONOMY.md`
- **Strategy Document**: `Project-Chronicle/separation/diagram_issues/AGGREGATED_DIAGRAM_STRATEGY_2025_12_17_04_09_26.md`
- **Implementation Tasks**: `Project-Chronicle/separation/diagram_issues/TODO_IMPLEMENTATION_TASKS_04_09_26.md`

---

**Document Status:** Complete Guide  
**Last Updated:** 2025-12-17  
**Version:** 1.0

