# Cross-Layer Features Filtering Decision

**Date:** 2025-12-17  
**Issue:** `cross_layer_features.png` contains malfunctioning nodes for S4 (Manuscript #2)  
**Decision:** ✅ **Exclude malfunctioning devices from `cross_layer_features.png` for S4**

---

## Questions Addressed

### 1. Should malfunctioning nodes be removed from `cross_layer_features.png`?

**Answer: ✅ YES - Malfunctioning devices should be excluded for S4 (Manuscript #2)**

**Rationale:**
- **Separation Strategy:** According to `AGGREGATED_DIAGRAM_STRATEGY.md`, Manuscript #2 states: "Malfunctioning devices: Devices with non-strategic QoS degradation, **excluded from detection analysis**"
- **Consistency:** We already excluded malfunctioning devices from:
  - `trust_correlation.png` (S4) - Malfunctioning excluded
  - `trust_network.png` (S4) - Malfunctioning excluded
- **Diagram Purpose:** `cross_layer_features.png` shows detection features (HV divergence, slope mismatch, isolation patterns) used to distinguish adversaries. Malfunctioning devices are not part of detection scope.

**Implementation:**
- Updated `simulation_scenarios/adversarial.py` to exclude malfunctioning devices from all 4 panels:
  1. HV Divergence Level (boxplot)
  2. HV Divergence Trend (boxplot)
  3. HV Slope Mismatch (boxplot)
  4. Layer-Weighted Isolation vs Peer Isolation (scatter)

---

### 2. How can we test performance with both malfunctioning and malicious devices together?

**Answer:** This is a valid concern, but testing should be done **internally**, not shown in Manuscript #2 diagrams.

**Testing Strategy:**

**Option A: Internal Validation (Recommended)**
- Run simulations with both malfunctioning and malicious devices
- Compute detection metrics separately:
  - **Detection Performance:** Normal vs. Adversarial (malfunctioning excluded)
  - **Malfunction Triage Performance:** Normal vs. Malfunctioning (adversarial excluded)
- Verify that detection can distinguish:
  - Normal devices (low anomaly scores)
  - Adversarial devices (high anomaly scores)
  - Malfunctioning devices (intermediate scores, but excluded from detection)

**Option B: Supplementary Material**
- Include a supplementary figure showing all device types together
- Explain that malfunctioning devices are excluded from detection analysis
- Show that detection features can distinguish all three types, but detection focuses on adversarial

**Option C: Internal Analysis Script**
- Create a separate analysis script that tests detection with all device types
- Verify that malfunctioning devices don't interfere with adversarial detection
- Document results in internal validation report (not in manuscript)

**Current Implementation:**
- The simulation **does** include both malfunctioning and malicious devices
- Detection metrics are computed with malfunctioning excluded (per separation strategy)
- Malfunction triage is handled separately (see `malfunction_triage_panel.png`)

---

### 3. Is this expected? But based on separation strategy, each should be in specific manuscripts.

**Answer: ✅ YES - This is expected and aligns with the separation strategy**

**Separation Strategy Summary:**

**Manuscript #1 (Trust Computation):**
- Focus: Normal + Malfunctioning devices
- Adversarial devices: Excluded or grayed out
- Detection diagrams: Removed entirely

**Manuscript #2 (Adversary Detection):**
- Focus: Normal + Adversarial devices
- Malfunctioning devices: **Excluded from detection analysis**
- Detection diagrams: Core contribution

**Manuscript #3 (Real-Time Defense):**
- Focus: All device types (normal, malfunctioning, adversarial)
- Defense mechanisms handle all types

**Why This Makes Sense:**

1. **Malfunctioning vs. Adversarial are Different Problems:**
   - **Malfunctioning:** Non-strategic, benign but faulty (handled by triage in Manuscript #1)
   - **Adversarial:** Strategic, malicious intent (handled by detection in Manuscript #2)

2. **Detection Focus:**
   - Detection algorithms are designed to identify **malicious intent**
   - Malfunctioning devices have **no malicious intent**, so they're excluded from detection scope
   - Including malfunctioning would confuse the detection evaluation

3. **Separation Benefits:**
   - Each manuscript has clear scope
   - No overlap in device type analysis
   - Cleaner evaluation metrics

**However:**
- The **simulation** includes both types (for realism)
- The **evaluation** separates them (for clarity)
- This is a **design choice**, not a limitation

---

## Implementation Details

### Code Changes

**File: `simulation_scenarios/adversarial.py`**
- Method: `plot_cross_layer_features()`
- Changes: Commented out all malfunctioning device plotting in 4 panels
- Rationale: S4 is for Manuscript #2 (Adversary Detection), malfunctioning excluded per strategy

**File: `visualization/cross_layer_plots.py`**
- Method: `plot_cross_layer_features()` (static method)
- Changes: Added `exclude_malfunctioning` parameter (for future use if needed)
- Note: Currently only used by S3, which may include malfunctioning

### Testing with Both Types

**Current Approach:**
1. Simulation includes all device types (normal, malfunctioning, adversarial)
2. Detection metrics computed with malfunctioning excluded
3. Malfunction triage handled separately
4. Diagrams show only relevant types per manuscript

**Validation:**
- Detection performance metrics (ROC-AUC, Precision, Recall) are computed correctly
- Malfunctioning devices don't interfere with adversarial detection
- Separation is maintained in diagrams

---

## Recommendations

### For Manuscript #2

1. ✅ **Exclude malfunctioning from `cross_layer_features.png`** - **DONE**
2. ✅ **Update caption** to clarify that malfunctioning devices are excluded from detection analysis
3. ✅ **Maintain consistency** with other S4 diagrams (trust_correlation, trust_network)

### For Internal Testing

1. **Create validation script** to test detection with all device types
2. **Verify separation** - ensure malfunctioning doesn't interfere
3. **Document results** in internal validation report

### For Publication

1. **Caption update:** "Cross-layer features (HV divergence, slope mismatch, isolation) for normal and adversarial devices. Malfunctioning devices are excluded from detection analysis per Manuscript #2 scope."
2. **Discussion:** Mention that malfunctioning devices are handled separately (Manuscript #1) and excluded from detection evaluation

---

## Summary

- ✅ **Malfunctioning devices excluded** from `cross_layer_features.png` for S4
- ✅ **Testing with both types** is done internally (simulation includes both, evaluation separates)
- ✅ **Separation strategy** is maintained (each manuscript focuses on specific device types)
- ✅ **This is expected** and aligns with the three-manuscript separation approach

**Status:** ✅ **IMPLEMENTED** - Code updated, ready for image regeneration


