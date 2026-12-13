# EMG Analysis Tool

EMG Analysis Tool is a desktop application for processing electromyography recordings. It supports single-file analysis, comparison of two recordings, and fatigue analysis over time.

---

## Features

### Single-file analysis

- Load raw EMG data from a CSV file.
- Apply a 20–450 Hz bandpass filter and a 50 Hz notch filter.
- Rectify the filtered signal.
- Detect contractions using an RMS threshold.
- Calculate time-domain features: RMS, MAV, ZCR, and WL.
- Calculate frequency-domain features: MNF and MDF.
- Display static Matplotlib plots and interactive PyQtGraph plots.
- Export the current plot.

### Two-file comparison

- Compare signals and detected contractions for files A and B.
- Use shared or independent onset-detection parameters.
- Ensemble-average normalized contraction profiles over 0–100%.
- Compare RMS, MAV, ZCR, WL, MNF, and MDF values.
- Display trend plots and a table containing means, standard deviations, and percentage changes.

### Fatigue analysis

- Calculate features in overlapping sliding windows.
- Configure window length and overlap.
- Plot spectral trends for MNF and MDF.
- Plot amplitude trends for RMS and MAV.
- Display a JASA diagram comparing RMS and MDF trends.
- Classify the dominant state as Muscle Fatigue, Force Increase, Recovery, or Force Decrease.

---

## Requirements

- Windows
- Python 3.10 or newer
- PyQt6
- NumPy
- pandas
- SciPy
- Matplotlib
- pyqtgraph

---
## Installation

Create a virtual environment and install the dependencies:

```powershell
py -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
python -m pip install PyQt6 numpy pandas scipy matplotlib pyqtgraph
```

If PowerShell blocks virtual environment activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\\.venv\\Scripts\\Activate.ps1
```

---
## Running the application

From the project directory, run:

```powershell
python main.py
```

---
## CSV format

The application requires at least these two columns:

| Column | Description |
| --- | --- |
| `emg smp0` | Sample number |
| `emg val0` | EMG signal value |

Filenames may include a participant identifier, session number, limb, and exercise type:

```text
<participant>_<technical-data>_p<session>_kl/kp_EMG_<exercise>.csv
```

Example:

```text
EP_2807_MADC_p6_kl_EMG_kon5kg.csv
```

The parser recognizes left and right limbs and exercises such as isometric contractions, concentric contractions with a load, squats before and after training, and treadmill, cycling, or rowing sessions.

---
## Analysis parameters

| Parameter | Default | Description |
| --- | --- | --- |
| Threshold K | 0.45 / 0.75| Multiplier applied to the mean RMS threshold |
| Minimal duration | 150 ms | Minimum duration of a retained contraction |
| Merge gap | 100 / 300 ms | Merges nearby active segments |
| Window length | 1.0 s | Sliding-window length for fatigue analysis |
| Overlap | 50% | Overlap between fatigue-analysis windows |

The default sampling frequency is 1000 Hz and is defined in `config.py`.

---
## Project structure

```text
main.py                 Application entry point and main Qt window
config.py               Parameters, statistics, and formatting
processing.py           Filtering, segmentation, and EMG features
pattern_parser.py       Metadata extraction from filenames
tables.py               Feature comparison table
QSS_style.py            Qt application stylesheet
plots/
  static.py             Matplotlib plots
  interactive.py        PyQtGraph plots
  utils.py              Shared plot utilities
views/
  start_view.py         Analysis-mode selection screen
  single_view.py        Single-file analysis
  compare_view.py       Two-file comparison
  fatigue_view.py       Fatigue analysis
```

---

## License

This project is licensed under the [MIT License](LICENSE).
