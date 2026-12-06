# 🛡️ IDGuard AI – Fake ID Card Detector

A lightweight, dark-themed cybersecurity dashboard MVP for rule-based ID card verification. Built for rapid hackathon deployment using **Python**, **Streamlit**, **Pillow**, **JSON**, **Regex**, and **datetime** — with **zero** heavy ML models, OpenCV, OCR engines, or external/paid APIs.

> ⚠️ **Disclaimer:** *This is a demonstration prototype and does not authenticate official government IDs.*

---

## ✨ Key Features

- **Dark Cybersecurity SOC Dashboard:** High-contrast dark interface with verdict badges, segmented risk meter (`0–100`), passed/failed check cards, warnings, and detailed reasoning.
- **In-Memory ID Image Upload (`JPG`, `JPEG`, `PNG`):** Displays the uploaded ID card and performs Pillow-based technical inspection (format, resolution, file size, aspect ratio). Images remain strictly in temporary RAM buffers and are never written to disk.
- **Deterministic Rule-Based Engine (`detector.py`):**
  - Mandatory field verification (`Full Name`, `ID Number`, `Institution Name`, `Date of Birth`, `Expiry Date`, plus ID card image check)
  - Regex ID syntax validation (`^IDG-\d{4}-\d{4}$`)
  - Temporal & expiry verification using Python `datetime`
  - Synthetic JSON registry lookup (`database.json`)
  - Revocation check and identity/institution/DOB/expiry mismatch detection
- **3-Tier Classification:**
  - `GENUINE` — All mandatory checks pass and the reference record matches.
  - `SUSPICIOUS` — Unknown ID number, expired credential, missing image, or incomplete fields.
  - `FAKE` — Strong fraud signal such as a confirmed field mismatch or revoked record.
- **One-Click Demo Mode:** Prefills synthetic credentials and generates in-memory Pillow ID card mockups to demonstrate all three outcomes (`GENUINE`, `SUSPICIOUS`, `FAKE`).
- **JSON Report Export:** Download a structured JSON verification report for any scan.
- **Session-Only History:** Tracks scans in temporary `st.session_state` memory only (automatically cleared when the session ends).

---

## 🛠️ Tech Stack

- **Language:** Python 3.10+
- **Frontend Dashboard:** Streamlit
- **Image Processing:** Pillow (in-memory only)
- **Verification Logic:** Python `json`, `re` (Regex), `datetime`

---

## 📁 Project Structure

```text
fakeid_detector/
├── app.py              # Streamlit dark-themed cybersecurity dashboard UI
├── detector.py         # Rule-based verification engine & demo card generator
├── database.json       # Synthetic reference registry (5 sample records)
├── requirements.txt    # Project dependencies (streamlit, Pillow)
├── README.md           # Documentation & run instructions
└── .gitignore          # Git ignore rules
```

---

## 🚀 How to Run the Project

### Prerequisites

- **Python 3.10 or higher** installed ([python.org](https://www.python.org/downloads/))
- **Git** installed (if cloning from GitHub)

### 1. Clone the Repository

```bash
git clone https://github.com/Gayathri-K15/fakeid_detector.git
cd fakeid_detector
```

### 2. Create & Activate a Virtual Environment (Recommended)

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Streamlit Application

```bash
streamlit run app.py
```

*(If `streamlit` is not recognized in your PATH on Windows, run:)*
```powershell
python -m streamlit run app.py
```

### 5. Open in Your Browser

Streamlit will print a local URL in the terminal — open it in your browser:
- **Local URL:** `http://localhost:8501`

---

## 🧪 How to Test All Outcomes (Demo Mode & Manual)

### Option A: Quick Demo Mode (Fastest)
1. On the **🔍 Verify ID Card** page, use the **Quick Demo Mode** selector at the top (or open **🧪 Demo Scenarios** in the sidebar).
2. Click **🚀 Load & Analyze Demo** to test:
   - **Genuine:** `Elena Vance` (`IDG-2025-1042`) or `Marcus Chen` (`IDG-2026-2088`) → `GENUINE`
   - **Suspicious (Unknown ID):** `Jordan Mercer` (`IDG-2026-9940`) → `SUSPICIOUS`
   - **Suspicious (Expired):** `Priya Nair` (`IDG-2021-0419`) → `SUSPICIOUS`
   - **Fake (Revoked):** `Victor Drago` (`IDG-2024-7731`) → `FAKE`
   - **Fake (Mismatched Record):** `IDG-2025-5510` with altered holder name/institution → `FAKE`

### Option B: Manual Verification
1. Upload a `.jpg`, `.jpeg`, or `.png` ID card image.
2. Fill in **Full Name**, **ID Number** (format `IDG-YYYY-NNNN`), **Institution Name**, **Date of Birth** (`YYYY-MM-DD`), and **Expiry Date** (`YYYY-MM-DD`).
3. Click **🛡️ Verify ID Card** to view the classification, risk score, passed/failed checks, warnings, and detailed reasons.
4. Click **📥 Download JSON Verification Report** to export the report.

---

## 🗄️ Synthetic Reference Database (`database.json`)

| ID Number | Full Name | Institution | Date of Birth | Expiry Date | Status | Expected Outcome |
|---|---|---|---|---|---|---|
| `IDG-2025-1042` | Elena Vance | CyberSec Institute | `1999-04-18` | `2028-12-31` | `active` | `GENUINE` |
| `IDG-2026-2088` | Marcus Chen | Meridian Tech University | `2001-09-22` | `2029-05-15` | `active` | `GENUINE` |
| `IDG-2021-0419` | Priya Nair | Apex Engineering College | `1998-11-05` | `2024-06-30` | `expired` | `SUSPICIOUS` |
| `IDG-2024-7731` | Victor Drago | Northbridge Academy | `1997-02-14` | `2028-03-10` | `revoked` | `FAKE` |
| `IDG-2025-5510` | Sarah Jenkins | Vanguard Research Lab | `2000-06-30` | `2028-08-31` | `active` | `FAKE` (if fields mismatched) |

---

## 🔒 Privacy & Data Handling

- Uploaded images are processed strictly in memory (`io.BytesIO`) and are **never saved to disk**.
- Verification history is kept only in temporary Streamlit session memory (`st.session_state`) and can be cleared anytime via **Clear Session Data**.
- **Disclaimer:** *This is a demonstration prototype and does not authenticate official government IDs.*
