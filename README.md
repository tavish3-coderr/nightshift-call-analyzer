# NightShift — Hospital Helpline Call Analyzer

A lightweight, zero-dependency Python command-line tool for analyzing hospital helpline call logs, visualizing operational metrics directly in the terminal, and generating timestamped shift handover reports.

## Overview

Hospital helpline teams handle high volumes of incoming requests across shifts—ranging from routine inquiries to urgent escalations. **NightShift** processes structured CSV call logs into actionable operational insights without requiring spreadsheets, external databases, or heavy analytics libraries.

Built entirely with Python's standard library (`csv` and `datetime`) and backed by **35 automated `pytest` unit tests**, the application emphasizes modular architecture, defensive data parsing, and clean separation between business logic and CLI presentation.

## Key Features

* **Record Inspection & Search:** Load and validate CSV datasets, view formatted call logs, and perform case-insensitive lookups by `call_id`.
* **Multi-Field Filtering:** Filter helpline records by `status`, `priority`, `category`, or `shift` with whitespace and case normalization.
* **Operational Data Analysis:**
  * Count calls across all key operational dimensions.
  * Calculate average resolution time (rounded to 2 decimal places) while safely ignoring blank, non-numeric, or invalid entries.
  * Track unresolved call volume and identify the most common call category.
* **Terminal Bar Charts:** Render aligned, text-based `#` bar charts directly in the terminal. Bars automatically scale to a maximum width of 30 characters so large datasets remain readable on standard terminal screens.
* **Shift Handover Reports (`.txt` Export):** Generate structured, timestamped handover summaries containing total calls, unresolved counts, priority distributions, status breakdowns, and average resolution times, and export them safely to `.txt` files.

## Project Structure

```text
nightshift-call-analyzer/
├── project.py          # Main CLI application and core analytics functions
├── test_project.py     # 35 unit tests covering all modules and edge cases
├── sample_calls.csv    # Sample dataset (120 synthetic helpline call records)
├── requirements.txt    # Testing dependency (pytest)
└── README.md           # Project documentation
```

## Getting Started

### Prerequisites

* Python 3.8 or higher

### Running the Application

1. Clone the repository and navigate into the project directory:
   ```bash
   git clone https://github.com/tavish3-coderr/nightshift-call-analyzer.git
   cd nightshift-call-analyzer
   ```
2. Run the program:
   ```bash
   python project.py
   ```
   *(On Windows, `py project.py` also works.)*

### Menu Options

| Option | Action |
| :---: | :--- |
| **1** | Display total number of recorded calls |
| **2** | Display all call records (blank resolution times shown as `N/A`) |
| **3** | Search for a specific call by `call_id` |
| **4** | Filter calls by `status`, `priority`, `category`, or `shift` |
| **5** | View full operational data analysis summary |
| **6** | Display terminal `#` bar charts (individual fields or all four) |
| **7** | Export a timestamped shift handover report (default: `shift_handover_report.txt`) |
| **8** | Exit the application |

## Sample Output

### Terminal Bar Chart
```text
Calls by status
---------------
Resolved:    ############################## 51
Pending:     ##################             32
In Progress: ###############                26
Escalated:   ######                         11
(Bars are scaled: the longest bar is 51 calls.)
```

### Shift Handover Report
```text
==================================================
NIGHTSHIFT - SHIFT HANDOVER REPORT
==================================================
Generated: 2026-10-02 06:00:00

Total calls: 120
Unresolved calls: 69
Average resolution time: 19.20 mins
Most common category: Medicine Enquiry (32 calls)

Priority counts:
  Routine: 72
  High: 36
  Urgent: 12

Status breakdown:
  Resolved: 51
  Pending: 32
  In Progress: 26
  Escalated: 11

End of report.
```

## Running Tests

Install `pytest` and run the full test suite from the project root:

```bash
pip install -r requirements.txt
pytest -v
```

The test suite (`test_project.py`) includes **35 unit tests** verifying:
* CSV loading, UTF-8 BOM handling, missing files, empty files, and missing-column validation.
* Case-insensitive ID lookup, field filtering, and rejection of unsupported filter fields.
* Resolution time parsing (including blank strings, `None`, negative numbers, `nan`, and `inf`).
* Bar chart scaling, alignment, and empty-dataset handling.
* Report formatting, `.txt` filename enforcement, and safe file I/O using `pytest`'s `tmp_path` fixture (so `sample_calls.csv` is never modified).

## Architecture & Design Decisions

* **Zero Runtime Dependencies:** `project.py` relies exclusively on Python's standard library (`csv`, `datetime`), making it portable and instant to run in any Python environment.
* **Separation of Concerns:** Core data-processing functions (`load_calls`, `filter_calls`, `count_by_field`, `average_resolution_time`, `build_bar_chart`, `build_report`) are pure input/output functions separated from CLI `input()`/`print()` handlers, enabling straightforward unit testing.
* **Defensive Data Handling:** Uses `utf-8-sig` to handle Excel-exported CSVs, normalizes missing fields safely, prevents division-by-zero when no valid resolution times exist, and enforces `.txt` extensions on exported reports to prevent accidentally overwriting source CSV files.

## Disclaimer

`sample_calls.csv` contains entirely synthetic data created for software demonstration and testing. This project is an educational data-analytics utility and is not intended for clinical decision-making, emergency response, or handling real patient health information (PHI).
