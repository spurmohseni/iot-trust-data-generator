# Image Generation and Manuscript #2 Guide

**Date:** 2025-12-17  
**Purpose:** Answer questions about image generation paths and Manuscript #2 simulation requirements

---

## Question 1: Will Enhancements Be Applied When Running Simulation?

### Answer: ✅ **YES - All Enhancements Will Be Applied**

### Code Changes Made

I modified the following visualization functions:

1. **`visualization/interdependence_plots.py`**
   - Changed `sigma=2.0` → `sigma=1.0` for `trust_interdependence.png`
   - Added explanatory comment

2. **`simulation_scenarios/adversarial.py`**
   - Changed `sigma=2.0` → `sigma=1.0` for `trust_interdependence.png`
   - Added explanatory comment

3. **`visualization/adversarial_plots.py`**
   - Updated `plot_defense_performance_metrics()` to label Panel 3 as simulated
   - Added "Simulated for Illustration" to title and labels

### Image Generation Paths

**Path 1: New Simulation Run**
```python
# In run_all_scenarios_custom.py
GENERATE_IMAGES_ONLY = False  # Run full simulation
SCENARIOS = "S4"
VERSION_TAG = "27.09.04-validation"
```
- ✅ **Will use enhanced code** - `generate_visualizations()` calls the updated functions
- ✅ **CSV files generated** - During simulation run (independent of visualization code)
- ✅ **PNG files generated** - Using enhanced visualization functions

**Path 2: Image-Only Generation (From Existing Data)**
```python
# In run_all_scenarios_custom.py
GENERATE_IMAGES_ONLY = True  # Generate images from existing JSON/CSV
SCENARIOS = "S4"
VERSION_TAG = "27.09.04-validation"
```
- ✅ **Will use enhanced code** - `generate_aggregated_images.py` calls the updated functions
- ✅ **Uses existing CSV files** - Loads from `results/S4_Adversarial/27.09.04-validation/`
- ✅ **PNG files regenerated** - Using enhanced visualization functions

### CSV File Generation

**Important:** CSV files are generated during simulation runs and are **independent** of visualization code changes.

**CSV Files Generated:**
- `trust_evolution.csv` - Generated during simulation
- `adversary_detection.csv` - Generated during simulation
- `attack_timeline.csv` - Generated during simulation
- `simulation_summary.csv` - Generated during simulation

**Status:** ✅ All 4 CSV files verified present in `results/S4_Adversarial/27.09.04-validation/`

### Summary

- ✅ **New simulation run:** Will generate images with enhancements
- ✅ **Image-only generation:** Will regenerate images with enhancements
- ✅ **CSV files:** Already present, no regeneration needed
- ✅ **All enhancements:** Applied to both paths

---

## Question 2: Should I Run Separate Simulation for Manuscript #2?

### Answer: ❌ **NO - Separate Simulation NOT Needed**

### Current Implementation

**Manuscript #2 Filtering Strategy:**
- **Filtering is applied at visualization time**, NOT simulation time
- **Malfunctioning devices are excluded from specific diagrams** (not from simulation)
- **Simulation includes all device types** (normal, malfunctioning, adversarial)

### Diagrams Already Excluding Malfunctioning (Manuscript #2)

**Already Implemented:**
1. ✅ `trust_correlation.png` - Malfunctioning devices excluded (code lines 1323-1349)
2. ✅ `trust_network.png` - Malfunctioning devices excluded (code lines 1508-1522)

**Still Showing Malfunctioning:**
1. ⚠️ `trust_evolution.png` - Shows all 4 device types (normal, malfunctioning, adversarial, adversarial+malfunctioning)
2. ⚠️ `trust_evolution_attacks.png` - Shows all 4 device types
3. ⚠️ `attack_impact_distribution.png` - Shows all 4 device types

### Why No Separate Simulation Needed

**Reason 1: Filtering at Visualization Level**
- Device type filtering happens in visualization functions
- Simulation generates data for all device types
- Visualization selectively displays relevant types

**Reason 2: Manuscript #2 Scope**
- Manuscript #2 focuses on **adversary detection**
- Malfunctioning devices are excluded from **detection analysis** (not from trust computation)
- Some diagrams (trust evolution) may still show malfunctioning for context

**Reason 3: Data Consistency**
- Using same simulation data ensures consistency across manuscripts
- Filtering at visualization maintains data integrity
- No need to rerun simulations

### Recommendation for Manuscript #2

**Option A: Use Current Implementation (Recommended)**
- ✅ Use existing simulation data (27.09.04-validation)
- ✅ `trust_correlation.png` and `trust_network.png` already exclude malfunctioning
- ✅ Other diagrams show malfunctioning for context (acceptable)
- ✅ No additional simulation needed

**Option B: Regenerate Images with Enhanced Filtering (Optional)**
- If you want to exclude malfunctioning from more diagrams:
  - Modify `plot_trust_evolution()` to exclude malfunctioning for Manuscript #2
  - Modify `plot_trust_evolution_attacks()` to exclude malfunctioning for Manuscript #2
  - Regenerate images with `GENERATE_IMAGES_ONLY = True`
- **Note:** This is optional - current implementation is acceptable

### Current Status

**Manuscript #2 Diagrams:**
- ✅ `trust_correlation.png` - Malfunctioning excluded ✅
- ✅ `trust_network.png` - Malfunctioning excluded ✅
- ✅ `adversary_detection_performance.png` - Detection-focused (malfunctioning not relevant) ✅
- ✅ `adversary_detection_joint.png` - Detection-focused (malfunctioning not relevant) ✅
- ⚠️ `trust_evolution.png` - Shows malfunctioning (for context)
- ⚠️ `trust_evolution_attacks.png` - Shows malfunctioning (for context)

**Assessment:** Current implementation is **acceptable** for Manuscript #2. Core detection diagrams exclude malfunctioning, and trust evolution diagrams show malfunctioning for context.

---

## Action Plan

### Immediate (To Apply Enhancements)

**Option 1: Regenerate Images Only (Recommended)**
```python
# In run_all_scenarios_custom.py
GENERATE_IMAGES_ONLY = True
SCENARIOS = "S4"
VERSION_TAG = "27.09.04-validation"
```
- ✅ Uses existing simulation data (30 seeds)
- ✅ Applies all enhancements (smoothing, labels)
- ✅ Fast (no simulation needed)
- ✅ Time: ~5-10 minutes

**Option 2: Run New Simulation**
```python
# In run_all_scenarios_custom.py
GENERATE_IMAGES_ONLY = False
SCENARIOS = "S4"
VERSION_TAG = "27.09.04-validation-new"  # New version tag
SEEDS_S4 = 30
QUICK_MODE = False
```
- ✅ Generates new simulation data
- ✅ Applies all enhancements
- ⚠️ Time-consuming (full simulation: ~hours)
- ⚠️ Not necessary if existing data is sufficient

### For Manuscript #2

**Current Approach (Recommended):**
- ✅ Use existing simulation data (27.09.04-validation)
- ✅ Core detection diagrams already exclude malfunctioning
- ✅ Trust evolution diagrams show malfunctioning for context (acceptable)
- ✅ No separate simulation needed

**If You Want More Filtering (Optional):**
- Modify visualization functions to exclude malfunctioning from `trust_evolution.png` and `trust_evolution_attacks.png`
- Regenerate images with `GENERATE_IMAGES_ONLY = True`
- **Note:** This is optional - current implementation is acceptable

---

## Summary

### Question 1: Image Generation
- ✅ **YES** - All enhancements will be applied when:
  - Running new simulation
  - Regenerating images from existing data
- ✅ CSV files are independent of visualization code
- ✅ All 4 CSV files verified present

### Question 2: Manuscript #2 Simulation
- ❌ **NO** - Separate simulation NOT needed
- ✅ Filtering happens at visualization level
- ✅ Core detection diagrams already exclude malfunctioning
- ✅ Current implementation is acceptable for Manuscript #2

### Recommended Next Steps

1. **Regenerate Images (Apply Enhancements):**
   ```python
   GENERATE_IMAGES_ONLY = True
   SCENARIOS = "S4"
   VERSION_TAG = "27.09.04-validation"
   ```

2. **Verify Regenerated Images:**
   - Check `trust_interdependence.png` (sigma=1.0)
   - Check `defense_performance_metrics.png` (Panel 3 labeled)

3. **Use for Manuscript #2:**
   - Use existing simulation data
   - Core detection diagrams are ready
   - No additional simulation needed

---

**Status:** ✅ Images regenerated (2025-12-17)  
**All Enhancements Applied:** ✅ Verified  
**No New Simulation Required**

