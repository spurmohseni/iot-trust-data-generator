# Image Aggregation Methodology with Multiple Seeds

**Last Updated:** 2025-01-XX  
**Status:** ✅ Complete Documentation

---

## Overview

This document explains how image aggregation is accomplished in this project when running simulations with multiple seeds. The aggregation process ensures that visualizations reflect statistical confidence by combining data from multiple independent simulation runs, while optimizing computational resources by generating images only at strategic points during the execution.

---

## 1. Image Generation Timing Strategy

### 1.1 Two-Phase Image Generation

When running simulations with multiple seeds (typically 20-30 seeds for publication-ready results), images are generated in **two specific phases**:

1. **First Seed Run (Seed Index = 1)**: 
   - Generates initial visualizations using data from the first seed
   - Provides immediate feedback during long-running simulations
   - Shows single-run results that may contain biases or specific patterns

2. **Last Seed Run (Seed Index = Total Seeds)**:
   - Generates **aggregated visualizations** using data from all seeds
   - Combines results from all previous seed runs
   - Produces statistically robust, publication-ready figures

### 1.2 Middle Seeds (Seed Index 2 to N-1)

- **Skip image generation** to save computational resources
- Still save individual seed JSON files for later aggregation
- Continue collecting data for the final aggregated images

### 1.3 Implementation Details

The seed index control is implemented via environment variables:

```python
# Set in run_all_scenarios_custom.py
os.environ['SEED_INDEX'] = str(i)  # 1-based index
os.environ['TOTAL_SEEDS'] = str(len(seeds))
os.environ['SEED_START'] = str(seeds[0])
```

Each simulation scenario checks these variables:

```python
# From simulation_scenarios/horizontal_only.py (lines 832-842)
seed_index = int(os.environ.get('SEED_INDEX', '1'))
total_seeds = int(os.environ.get('TOTAL_SEEDS', '1'))
should_generate_images = (total_seeds == 1) or (seed_index == 1) or (seed_index == total_seeds)

if should_generate_images:
    logger.info(f"Generating visualizations (seed {seed_index}/{total_seeds})...")
    self.generate_visualizations()
else:
    logger.info(f"Skipping visualizations (seed {seed_index}/{total_seeds}, only first/last generate images)")
```

---

## 2. How Multiple Seeds Help Diagrams

### 2.1 Statistical Robustness

Multiple seeds provide several key benefits:

1. **Reduced Bias**: Single runs may exhibit specific patterns or biases due to random initialization, data generation, or network topology. Aggregating across seeds averages out these idiosyncrasies.

2. **Smoother Curves**: ROC curves, PR curves, and trust evolution plots become smoother and more representative when averaged across multiple runs.

3. **Confidence Intervals**: For metrics that support it, multiple seeds enable calculation of confidence intervals, showing the variability of results.

4. **Realistic Patterns**: Aggregated results better represent the expected behavior of the system under typical conditions, rather than a single potentially atypical run.

### 2.2 Aggregation Methods

The project uses different aggregation strategies depending on the data type:

#### Detection Scores (S1, S3, S4)
- **Method**: Average detection/anomaly scores across all seeds
- **Implementation**: `np.mean(all_scores, axis=0)`
- **Location**: `visualization/result_aggregation.py:81, 177, 374`

#### Ground Truth
- **Method**: Majority vote (device is adversary if >50% of seeds identify it)
- **Implementation**: `np.mean(all_ground_truth_aligned, axis=0) > 0.5`
- **Location**: `visualization/result_aggregation.py:87, 183, 380`

#### ROC/PR Curves
- **Method**: Interpolate curves to common points, then average
- **Implementation**: `_average_roc_curves()` and `_average_pr_curves()`
- **Location**: `visualization/result_aggregation.py:470-549`

#### Performance Metrics
- **Method**: Average across seeds (precision, recall, F1, accuracy)
- **Implementation**: `np.mean([metric for each seed])`
- **Location**: `visualization/result_aggregation.py:196-209, 393-406`

---

## 3. Diagrams That Rely on Multiple Runs

### 3.1 Detection Performance Diagrams (Primary Use of Aggregation)

These diagrams **require** multiple seed aggregation to be meaningful:

#### ROC Curves (Receiver Operating Characteristic)
- **Why**: Single-run ROC curves can be jagged and may not represent true classifier performance
- **Aggregation**: Interpolates all seed ROC curves to common FPR points, then averages TPR values
- **Result**: Smooth, representative ROC curve showing expected performance
- **Scenarios**: S1, S3, S4 (adversary detection scenarios)

#### PR Curves (Precision-Recall)
- **Why**: Similar to ROC, single-run PR curves can be noisy
- **Aggregation**: Interpolates all seed PR curves to common recall points, then averages precision values
- **Result**: Smooth PR curve for imbalanced datasets
- **Scenarios**: S1, S3, S4

#### Detection Score Distributions
- **Why**: Shows how well the detection algorithm separates adversaries from normal devices
- **Aggregation**: Uses averaged detection scores across all seeds
- **Result**: More representative distribution showing typical separation quality
- **Scenarios**: S1, S3, S4

#### Confusion Matrix Metrics
- **Why**: Single-run confusion matrices can be misleading due to random variations
- **Aggregation**: Computes confusion matrix from aggregated scores and ground truth
- **Result**: More stable precision, recall, F1, and accuracy metrics
- **Scenarios**: S1, S3, S4

### 3.2 Diagrams Enhanced by Multiple Runs (Smoothing and Confidence)

These diagrams benefit from aggregation but can also work with single runs:

#### Trust Evolution Plots
- **Why**: Single runs may show unusual trust patterns due to specific random seeds
- **Current Status**: ❌ **NOT aggregated** - Uses single-run trust evolution from CSV file (typically last seed)
- **Data Storage**: Trust evolution is saved to CSV files (`trust_evolution.csv`), NOT in seed JSON files
- **Seed JSON Contents**: Seed JSON files contain detection data (scores, ROC curves) but NOT trust evolution arrays
- **Future Enhancement**: Could load trust evolution CSV files from all seeds and average them for smoother curves
- **Scenarios**: S1, S2, S3, S4

#### Trust Correlation Heatmaps
- **Why**: Correlation patterns can vary between seeds
- **Aggregation**: Currently uses single-run data
- **Future Enhancement**: Could show average correlations or confidence intervals
- **Scenarios**: S1, S2, S3, S4

#### Network Topology Visualizations
- **Why**: Network structure is typically fixed, but trust relationships vary
- **Aggregation**: Currently uses single-run data
- **Scenarios**: S1, S2, S3, S4

---

## 4. Diagrams Using Aggregation for Confidence Intervals

### 4.1 Current Implementation

Currently, the project focuses on **averaging** rather than confidence intervals. However, the infrastructure supports confidence interval calculation:

#### Detection Metrics
- **Current**: Average precision, recall, F1, accuracy across seeds
- **Potential**: Could add ±1 standard deviation confidence intervals
- **Location**: `visualization/result_aggregation.py:196-209`

#### ROC/PR AUC Values
- **Current**: Average AUC across seeds
- **Potential**: Could show AUC distribution and confidence intervals
- **Location**: `visualization/result_aggregation.py:495, 537`

### 4.2 Future Enhancements

The aggregation framework could be extended to include:

1. **Confidence Intervals for Metrics**: Show mean ± 95% CI for precision, recall, F1
2. **ROC Curve Confidence Bands**: Show upper/lower bounds around averaged ROC curve
3. **Trust Evolution Confidence Bands**: Show variability in trust evolution across seeds
4. **Detection Score Distributions**: Show variance in score distributions across seeds

---

## 5. Aggregation Process Flow

### 5.1 During Simulation Runs

```
Seed 1 (First):
  ├── Run simulation
  ├── Save seed-1001.json
  ├── Generate images (single-run data)
  └── Save to docs/images/{VERSION}/{SCENARIO}/

Seeds 2 to N-1 (Middle):
  ├── Run simulation
  ├── Save seed-{N}.json
  └── Skip image generation (save time)

Seed N (Last):
  ├── Run simulation
  ├── Save seed-{N}.json
  ├── Aggregate data from all seeds (seed-{START} to seed-{N})
  ├── Generate aggregated images
  └── Save to docs/images/{VERSION}/{SCENARIO}/
```

### 5.2 Aggregation Code Path

The aggregation happens in `generate_visualizations()` when `seed_index == total_seeds`:

```python
# From simulation_scenarios/horizontal_only.py (lines 450-459)
seed_index = int(os.environ.get('SEED_INDEX', '1'))
total_seeds = int(os.environ.get('TOTAL_SEEDS', '1'))
seed_start = int(os.environ.get('SEED_START', '1001'))
version_tag = os.environ.get('SIM_VERSION') or os.environ.get('FIG_VERSION')

# Only pass aggregation params if it's the last seed
if seed_index == total_seeds and total_seeds > 1 and version_tag:
    self.plot_detection_panels(output_dir, 
                              seed_start=seed_start, 
                              total_seeds=total_seeds, 
                              version_tag=version_tag)
else:
    self.plot_detection_panels(output_dir)  # Single-run mode
```

### 5.3 Post-Simulation Aggregation

After all seeds complete, aggregated images can be regenerated without re-running simulations:

```python
# From visualization/generate_aggregated_images.py
from visualization.generate_aggregated_images import generate_all_aggregated_images

# Regenerate aggregated images from existing seed JSON files
results = generate_all_aggregated_images(version_tag="14.09.04")
```

This is useful for:
- Regenerating images after code changes
- Creating images for different visualization styles
- Updating figures without re-running expensive simulations

---

## 6. Scenario-Specific Aggregation

### 6.1 S1 (Horizontal Only)

**Aggregated Data:**
- Detection scores (averaged)
- Ground truth (majority vote)
- Detection threshold (averaged)
- ROC/PR curves (interpolated and averaged)

**Single-Run Data:**
- Trust evolution (from first or last seed)
- Trust correlation heatmap
- Network topology

**Key Files:**
- Aggregation: `visualization/result_aggregation.py:aggregate_s1_detection_data()`
- Generation: `visualization/generate_aggregated_images.py:generate_s1_aggregated_images()`

### 6.2 S2 (Vertical Only)

**Note**: S2 does not have adversary detection, so no aggregation is needed for detection diagrams.

**Single-Run Data:**
- Trust evolution
- Infrastructure behavior analysis
- QoS correlation plots

### 6.3 S3 (Joint Trust)

**Aggregated Data:**
- Anomaly scores (averaged)
- Ground truth (majority vote)
- ROC/PR curves (interpolated and averaged)
- Detection metrics (averaged)

**Single-Run Data:**
- Horizontal trust evolution
- Vertical trust evolution
- Joint trust evolution
- Cross-layer feature analysis

**Key Files:**
- Aggregation: `visualization/result_aggregation.py:aggregate_s3_detection_data()`
- Generation: `visualization/generate_aggregated_images.py:generate_s3_aggregated_images()`

### 6.4 S4 (Adversarial)

**Aggregated Data:**
- Anomaly scores (averaged)
- Ground truth (majority vote)
- ROC/PR curves (interpolated and averaged)
- Detection metrics (averaged)
- Defense performance metrics (averaged)
- Network resilience metrics (averaged)

**Single-Run Data:**
- Trust evolution with attacks
- Attack timeline
- Network topology

**Key Files:**
- Aggregation: `visualization/result_aggregation.py:aggregate_s4_detection_data()`
- Generation: `visualization/generate_aggregated_images.py:generate_s4_aggregated_images()`

---

## 7. What Data is Stored in Seed JSON Files?

### 7.1 Contents of seed-{N}.json Files

**Important Clarification**: Seed JSON files do **NOT** contain trust evolution data. They contain:

#### Detection Data (for Aggregation)
- `detection_scores` or `anomaly_scores`: Array of detection scores for each device
- `adversary_indices`: List of device indices that are adversaries (ground truth)
- `detection_threshold`: Threshold value used for detection
- `roc_curves`: ROC and PR curve data (fpr, tpr, precision, recall, auc values)

#### Summary Metrics (Scalar Values)
- `final_trust_mean`: Average trust at final time step (scalar, not full evolution)
- `precision`, `recall`, `f1_score`, `accuracy`: Detection performance metrics
- `auc_roc`, `auc_pr`: Area under curve metrics
- Various other summary statistics

#### What is NOT in Seed JSON Files
- ❌ **Trust Evolution Arrays**: Full trust evolution over time (shape: time_steps × devices)
- ❌ **Trust Evolution CSV Data**: This is saved separately to `trust_evolution.csv` files

### 7.2 Trust Evolution Storage

Trust evolution data is stored separately:

1. **CSV Files**: `results/{SCENARIO}/trust_evolution.csv`
   - Contains full trust evolution matrix (time_steps × devices)
   - Typically overwritten by each seed run (last seed's data remains)
   - Format: Each row is a time step, each column is a device

2. **Why Not in JSON?**
   - Trust evolution arrays are large (e.g., 100 time steps × 1000 devices = 100,000 values)
   - JSON files would become very large if storing full evolution
   - CSV format is more efficient for large numerical arrays
   - Detection data (smaller arrays) fits well in JSON

### 7.3 How Trust Evolution Could Be Aggregated

Currently, trust evolution is **NOT aggregated**. To aggregate it, we would need to:

1. **Load CSV files from all seeds**:
   ```python
   all_trust_evolutions = []
   for seed_num in range(seed_start, seed_start + total_seeds):
       csv_file = version_dir / f"seed-{seed_num}/trust_evolution.csv"
       # Or: main_dir / f"trust_evolution_seed_{seed_num}.csv"
       trust_evolution = pd.read_csv(csv_file).values
       all_trust_evolutions.append(trust_evolution)
   ```

2. **Average across seeds**:
   ```python
   aggregated_trust_evolution = np.mean(all_trust_evolutions, axis=0)
   # Shape: (time_steps, devices) - averaged across seeds
   ```

3. **Benefits**:
   - Smoother trust evolution curves
   - Reduced noise from single-run variations
   - More representative of expected system behavior

4. **Current Limitation**:
   - Trust evolution CSV files are typically overwritten by each seed
   - Only the last seed's trust evolution is preserved in the main CSV
   - To enable aggregation, we'd need to save per-seed CSV files

### 7.4 Why Detection Data Helps Diagrams (But Trust Evolution Doesn't Use It)

The fields in `seed-{N}.json` files help create smoother diagrams for **detection performance** (ROC, PR curves, detection scores), but they do **NOT** directly help with trust evolution diagrams because:

1. **Trust evolution is not in seed JSON files** - it's in separate CSV files
2. **Trust evolution is not currently aggregated** - uses single-run data
3. **Detection data aggregation works** because it's stored in seed JSON files and aggregated across seeds

**To make trust evolution smoother**, we would need to:
- Save trust evolution CSV files per seed (or in seed-specific directories)
- Load all seed CSV files during aggregation
- Average the trust evolution matrices across seeds

## 8. Technical Implementation Details

### 8.1 ROC Curve Averaging Algorithm

```python
def _average_roc_curves(all_roc_curves: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """
    Average ROC curves by interpolating them to a common set of points.
    
    Process:
    1. Define common FPR points (0 to 1, 100 points)
    2. For each seed's ROC curve:
       - Interpolate TPR values at common FPR points
       - Store interpolated TPR values
    3. Average TPR values across all seeds at each FPR point
    4. Compute average AUC (or calculate from averaged curve)
    """
    fpr_common = np.linspace(0, 1, 100)  # Common FPR points
    tpr_values = []
    all_aucs = []
    
    for curve in all_roc_curves:
        fpr = np.array(curve.get('fpr', []))
        tpr = np.array(curve.get('tpr', []))
        if len(fpr) > 1 and len(tpr) > 1:
            interp = interp1d(fpr, tpr, kind='linear', bounds_error=False, fill_value=(0, 1))
            tpr_interp = interp(fpr_common)
            tpr_values.append(tpr_interp)
            if 'auc' in curve:
                all_aucs.append(curve['auc'])
    
    avg_tpr = np.mean(tpr_values, axis=0)
    avg_auc = np.mean(all_aucs) if all_aucs else auc(fpr_common, avg_tpr)
    
    return {
        'fpr': fpr_common.tolist(),
        'tpr': avg_tpr.tolist(),
        'auc': float(avg_auc)
    }
```

### 8.2 Detection Score Aggregation

```python
def aggregate_s1_detection_data(...):
    """
    Aggregate detection scores across multiple seeds.
    
    Process:
    1. Load all seed JSON files (seed-{START}.json to seed-{END}.json)
    2. Extract detection scores from each seed
    3. Average scores: aggregated_scores = np.mean(all_scores, axis=0)
    4. Majority vote for ground truth: aggregated_gt = np.mean(all_gt, axis=0) > 0.5
    5. Average threshold: aggregated_threshold = np.mean(thresholds)
    """
    all_scores = []
    all_ground_truth = []
    thresholds = []
    
    for seed_num in range(seed_start, seed_start + total_seeds):
        seed_file = version_dir / f"seed-{seed_num}.json"
        # Load and extract data...
        all_scores.append(scores)
        all_ground_truth.append(ground_truth)
        thresholds.append(threshold)
    
    aggregated_scores = np.mean(all_scores, axis=0)
    aggregated_ground_truth = np.mean(all_ground_truth_aligned, axis=0) > 0.5
    aggregated_threshold = np.mean(thresholds)
    
    return {
        'detection_scores': aggregated_scores,
        'ground_truth': aggregated_ground_truth,
        'detection_threshold': aggregated_threshold
    }
```

---

## 9. Benefits of This Approach

### 8.1 Computational Efficiency

- **Saves Time**: Only generates images twice (first and last seed) instead of N times
- **Reduces I/O**: Fewer file writes during long simulation runs
- **Maintains Progress**: First seed images provide early feedback

### 8.2 Statistical Quality

- **Robust Results**: Aggregated images represent expected system behavior
- **Smooth Curves**: Averaged ROC/PR curves are more interpretable
- **Reduced Bias**: Multiple seeds average out random variations

### 8.3 Flexibility

- **Post-Processing**: Can regenerate aggregated images without re-running simulations
- **Version Control**: Each version tag maintains its own aggregated results
- **Selective Regeneration**: Can regenerate specific scenarios or diagram types

---

## 10. Summary

### Key Points

1. **Image Generation Timing**: Images are generated only during the first seed (for early feedback) and last seed (for aggregated results).

2. **Aggregation Benefits**: Multiple seeds provide:
   - Smoother, more realistic curves (ROC, PR curves)
   - Reduced bias from single-run idiosyncrasies
   - Statistical robustness for detection performance metrics
   - Foundation for confidence intervals (future enhancement)

3. **Primary Aggregation Use**: Detection performance diagrams (ROC curves, PR curves, detection scores, confusion matrices) rely heavily on aggregation to be meaningful.

4. **Trust Evolution Status**: 
   - ❌ **NOT aggregated** - Currently uses single-run data from CSV file
   - Trust evolution is **NOT stored in seed JSON files** (only detection data is)
   - Trust evolution is saved to CSV files, typically overwritten by each seed
   - To aggregate trust evolution, we'd need per-seed CSV files and averaging logic

5. **Data Storage**:
   - **Seed JSON files**: Detection data (scores, ROC curves, metrics) - used for aggregation
   - **CSV files**: Trust evolution arrays - currently NOT aggregated

6. **Post-Processing**: Aggregated images can be regenerated from existing seed JSON files without re-running simulations (for detection diagrams only; trust evolution would need CSV aggregation).

### Diagram Classification

| Diagram Type | Aggregation Status | Reason |
|-------------|-------------------|---------|
| ROC Curves | ✅ **Required** | Single runs are jagged; aggregation provides smooth, representative curves |
| PR Curves | ✅ **Required** | Similar to ROC; aggregation essential for meaningful results |
| Detection Scores | ✅ **Required** | Aggregation shows typical separation quality |
| Confusion Matrix | ✅ **Required** | Single-run matrices can be misleading |
| Trust Evolution | ❌ **Not Aggregated** | Currently single-run from CSV; trust evolution NOT in seed JSON files; would need per-seed CSV files to aggregate |
| Trust Correlation | ⚠️ **Enhanced** | Currently single-run; could show confidence intervals |
| Network Topology | ❌ **Not Needed** | Structure is fixed; trust relationships vary but visualization is structural |

---

## References

- **Aggregation Code**: `visualization/result_aggregation.py`
- **Image Generation**: `visualization/generate_aggregated_images.py`
- **Simulation Control**: `run_all_scenarios_custom.py`
- **Scenario Implementations**: 
  - `simulation_scenarios/horizontal_only.py`
  - `simulation_scenarios/joint_trust.py`
  - `simulation_scenarios/adversarial.py`

---

**Document Version**: 1.0  
**Last Review**: 2025-01-XX

