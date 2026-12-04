# Standard Device Type Taxonomy

**Date:** 2025-12-17  
**Purpose:** Standard taxonomy for device type classification across all manuscripts  
**Status:** Official Standard  
**Version:** 1.0

---

## Executive Summary

This document defines the **standard device type taxonomy** used consistently across Manuscripts #1, #2, and #3. The taxonomy is **compositional** (based on orthogonal properties) and uses **ground-truth evaluation labels** to distinguish device types.

**Key Principle:** Device types are **ground-truth evaluation labels** used for simulation and evaluation, not detected classifications produced by algorithms.

---

## 1. Compositional Taxonomy Structure

### 1.1 Orthogonal Properties

Device types are defined by three orthogonal properties:

1. **Intent Axis**: `Benign` vs `Malicious`
   - **Benign**: Devices operating with honest intent, following expected protocols
   - **Malicious**: Devices executing strategic adversarial behavior (attacks, manipulation)

2. **Reliability Axis**: `Healthy` vs `Malfunctioning`
   - **Healthy**: Devices operating within expected QoS profiles and functional specifications
   - **Malfunctioning**: Devices exhibiting non-strategic QoS degradation (random failures, load-induced slowdowns) without adversarial intent

3. **Victimization Status**: `Not Victimized` vs `Victimized` (transient property)
   - **Not Victimized**: Device not currently targeted by attacks
   - **Victimized**: Device currently targeted by attacks (e.g., bad-mouthing attacks) during specific time windows
   - **Note**: Victimization is a **computed property** during attack periods, not a ground-truth type

### 1.2 Device Type Combinations

Based on the orthogonal properties, we define four **ground-truth device types**:

| Device Type | Intent | Reliability | Description |
|------------|-------|------------|-------------|
| **Normal** | Benign | Healthy | Devices operating within expected QoS profiles and functional specifications |
| **Malfunctioning** | Benign | Malfunctioning | Devices exhibiting non-strategic QoS degradation (random failures, load-induced slowdowns) without adversarial intent |
| **Malicious** | Malicious | Healthy | Devices executing strategic adversarial behavior (Sybil, bad-mouthing, collusion, on-off, selective attacks) |
| **Malicious + Malfunctioning** | Malicious | Malfunctioning | Devices that are both malicious (strategic attacks) and malfunctioning (non-strategic QoS degradation) |

**Note:** "Malicious" and "Adversarial" are used interchangeably. "Adversarial" is preferred in Manuscript #2 (Adversary Detection) for clarity.

### 1.3 Computed Groups (Not Ground-Truth Types)

**Attack Victims**: Normal devices that are **victimized** during attack periods (computed group, not ground-truth type)
- **Definition**: Normal devices (`Benign × Healthy`) that are targeted by attacks (e.g., bad-mouthing) during specific time windows
- **Property**: Transient - devices can become victims during attacks and return to normal after attacks
- **Usage**: Used in Manuscript #2 (Adversary Detection) to distinguish attack victims from true adversaries
- **Notation**: `V_i(t)` = 1 if device `i` is victimized at time `t`, 0 otherwise

---

## 2. Notation Standardization

### 2.1 Ground-Truth Classes

**Formal Notation:**
- `C_i ∈ {Normal, Malfunctioning, Malicious, Malicious+Malfunctioning}`: Ground-truth class for device `i`
- `C = {C_1, C_2, ..., C_N}`: Ground-truth class vector for all devices

**Code Notation:**
- `normal_indices`: Array of device indices with `C_i = Normal`
- `malfunctioning_indices`: Array of device indices with `C_i = Malfunctioning`
- `adversary_indices` or `malicious_indices`: Array of device indices with `C_i = Malicious` or `C_i = Malicious+Malfunctioning`
- `pure_adversary_indices`: Array of device indices with `C_i = Malicious` (not malfunctioning)
- `pure_malfunctioning_indices`: Array of device indices with `C_i = Malfunctioning` (not malicious)
- `malicious_malfunctioning_indices`: Array of device indices with `C_i = Malicious+Malfunctioning`

### 2.2 Detected Classifications

**Formal Notation:**
- `Ĉ_i ∈ {Normal, Adversarial, ...}`: Detected classification for device `i` (produced by detection algorithm)
- `Ĉ = {Ĉ_1, Ĉ_2, ..., Ĉ_N}`: Detected classification vector

**Code Notation:**
- `detected_adversaries`: Array of device indices detected as adversarial by detection algorithm
- `detected_normal`: Array of device indices detected as normal by detection algorithm

**Key Distinction:**
- Ground-truth classes (`C_i`) are used for **evaluation** (simulation setup, metric computation)
- Detected classifications (`Ĉ_i`) are produced by **algorithms** (detection, defense)

---

## 3. Usage Guidelines by Manuscript

### 3.1 Manuscript #1 (Trust Computation)

**Device Types Explained:**
- **Normal**: Detailed explanation (operating within expected QoS profiles)
- **Malfunctioning**: Detailed explanation (non-strategic QoS degradation)
- **Malicious/Adversarial**: Minimal mention (exist in simulations for realism, but adversary detection is outside scope)

**Device Types in Figures:**
- **Shown**: Normal and Malfunctioning (primary focus)
- **Filtered/Grayed Out**: Malicious devices (if present, shown in gray for trust model validation context)

**Notation:**
- Use "adversarial" or "malicious" interchangeably
- Prefer "adversarial" when referring to devices in trust evolution context
- Use `adversary_indices` in code

### 3.2 Manuscript #2 (Adversary Detection)

**Device Types Explained:**
- **Normal**: Detailed explanation (operating within expected QoS profiles)
- **Malicious/Adversarial**: Detailed explanation (strategic adversarial behavior)
- **Attack Victims**: Detailed explanation (normal devices targeted by attacks, computed group)
- **Malfunctioning**: Minimal mention (excluded from detection analysis)

**Device Types in Figures:**
- **Shown**: Normal, Adversarial, Attack Victims (primary focus)
- **Optional**: Malfunctioning (shown but not analyzed)

**Notation:**
- Use "adversarial" consistently (preferred term for detection context)
- Use `adversary_indices` in code
- Distinguish between ground-truth `C_i = Malicious` and detected `Ĉ_i = Adversarial`

### 3.3 Manuscript #3 (Real-Time Defense)

**Device Types Explained:**
- **Normal**: Detailed explanation (operating within expected QoS profiles)
- **Malfunctioning**: Detailed explanation (non-strategic QoS degradation, excluded from defense mechanisms - malfunction-aware design)
- **Malicious/Adversarial**: Minimal mention (detected by downstream detection system)

**Device Types in Figures:**
- **Shown**: Normal, Malfunctioning, Adversarial (all relevant to defense)
- **Focus**: Malfunction-aware design (excluding malfunctioning devices from defense mechanisms)

**Notation:**
- Use "adversarial" or "malicious" interchangeably
- Prefer "adversarial" when referring to devices in defense context
- Use `adversary_indices` in code

---

## 4. Terminology Consistency Rules

### 4.1 Preferred Terms

**For Device Types:**
- **Normal**: Always use "Normal" (not "honest", "benevolent", "legitimate")
- **Malfunctioning**: Always use "Malfunctioning" (not "faulty", "degraded", "unreliable")
- **Malicious/Adversarial**: Use "Adversarial" in Manuscript #2, "Malicious" or "Adversarial" in others (be consistent within each manuscript)

**For Detection Context:**
- **Adversary Detection**: Preferred term (not "malicious device detection", "attacker detection")
- **Attack Victims**: Preferred term (not "victimized devices", "targeted devices")

### 4.2 Code Naming Conventions

**Indices Arrays:**
- `normal_indices`: Normal devices
- `malfunctioning_indices`: Malfunctioning devices
- `adversary_indices`: Adversarial/malicious devices (preferred over `malicious_indices`)
- `pure_adversary_indices`: Adversarial devices that are not malfunctioning
- `pure_malfunctioning_indices`: Malfunctioning devices that are not adversarial
- `malicious_malfunctioning_indices`: Devices that are both adversarial and malfunctioning

**Detection Arrays:**
- `detected_adversaries`: Devices detected as adversarial by detection algorithm
- `detected_normal`: Devices detected as normal by detection algorithm

### 4.3 Figure Legend Labels

**Standard Legend Labels:**
- **Normal**: "Normal" (green/blue color)
- **Malfunctioning**: "Malfunctioning" (orange/yellow color)
- **Adversarial/Malicious**: "Adversarial" or "Malicious" (red color)
- **Attack Victims**: "Attack Victims" (orange color, distinct from malfunctioning)
- **Malicious + Malfunctioning**: "Malicious + Malfunctioning" (red-orange color)

---

## 5. Examples and Usage

### 5.1 Example: Device Type Assignment

```python
# Ground-truth device type assignment
num_devices = 1000
adversary_ratio = 0.15
malfunctioning_ratio = 0.08

# Select adversaries (malicious devices)
adversary_indices = np.random.choice(num_devices, int(num_devices * adversary_ratio), replace=False)

# Select malfunctioning devices (can overlap with adversaries)
malfunctioning_indices = np.random.choice(num_devices, int(num_devices * malfunctioning_ratio), replace=False)

# Compute device type combinations
malicious_malfunctioning_indices = np.intersect1d(adversary_indices, malfunctioning_indices)
pure_adversary_indices = np.setdiff1d(adversary_indices, malfunctioning_indices)
pure_malfunctioning_indices = np.setdiff1d(malfunctioning_indices, adversary_indices)
normal_indices = np.setdiff1d(np.arange(num_devices), 
                              np.union1d(adversary_indices, malfunctioning_indices))

# Ground-truth class assignment
ground_truth_classes = np.full(num_devices, 'Normal')
ground_truth_classes[pure_adversary_indices] = 'Malicious'
ground_truth_classes[pure_malfunctioning_indices] = 'Malfunctioning'
ground_truth_classes[malicious_malfunctioning_indices] = 'Malicious+Malfunctioning'
```

### 5.2 Example: Attack Victim Computation

```python
# Attack victims are computed during attack periods
# Normal devices targeted by bad-mouthing attacks become victims
attack_victims = []
for device_idx in normal_indices:
    if is_targeted_by_attack(device_idx, attack_events):
        attack_victims.append(device_idx)

# Attack victims are a computed group, not a ground-truth type
# They remain Normal in ground-truth, but are marked as victims during attacks
```

### 5.3 Example: Figure Filtering for Manuscript #1

```python
# Filter devices for Manuscript #1 (show only normal + malfunctioning)
if manuscript_filter == 'm1':
    shown_indices = np.concatenate([normal_indices, malfunctioning_indices])
    # Adversarial devices are excluded or grayed out
    adversarial_shown = False
else:
    shown_indices = np.arange(num_devices)  # Show all devices
    adversarial_shown = True
```

---

## 6. Migration Guide

### 6.1 Updating Existing Code

**Step 1:** Replace inconsistent terminology
- Search for "honest", "benevolent", "legitimate" → replace with "Normal"
- Search for "faulty", "degraded", "unreliable" → replace with "Malfunctioning"
- Standardize "adversary" vs "malicious" based on manuscript context

**Step 2:** Update array names
- Ensure all code uses `adversary_indices` (not `malicious_indices` or `attacker_indices`)
- Verify `normal_indices`, `malfunctioning_indices` are used consistently

**Step 3:** Update figure legends
- Use standard legend labels from Section 4.3
- Ensure colors match standard (green/blue for normal, orange/yellow for malfunctioning, red for adversarial)

### 6.2 Updating Existing Figures

**Manuscript #1:**
- Filter figures to show only normal + malfunctioning
- Gray out or remove adversarial devices
- Update legends to match filtered content

**Manuscript #2:**
- Show all device types relevant to detection
- Distinguish between ground-truth and detected classifications in legends
- Use "Adversarial" consistently

**Manuscript #3:**
- Show all device types relevant to defense
- Highlight malfunction-aware design (exclude malfunctioning from defense mechanisms)
- Use "Adversarial" or "Malicious" consistently

---

## 7. Validation Checklist

When implementing this taxonomy, verify:

- [ ] All device types are defined using the compositional taxonomy
- [ ] Ground-truth classes (`C_i`) are distinguished from detected classifications (`Ĉ_i`)
- [ ] Terminology is consistent within each manuscript
- [ ] Code uses standard array names (`normal_indices`, `adversary_indices`, etc.)
- [ ] Figure legends use standard labels
- [ ] Attack victims are treated as computed groups, not ground-truth types
- [ ] Each manuscript explains only the device types relevant to its contribution

---

## 8. References

- **Compositional Taxonomy**: Based on orthogonal properties (intent × reliability × victimization)
- **Ground-Truth Evaluation**: Device types are evaluation labels, not algorithm outputs
- **Manuscript-Specific Usage**: Each manuscript explains only relevant device types

---

**Document Status:** Official Standard  
**Last Updated:** 2025-12-17  
**Version:** 1.0  
**Maintained By:** Project Documentation

