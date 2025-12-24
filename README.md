# 🧾 Automated Template Filling System (AI-Assisted)

![Python](https://img.shields.io/badge/Python-3.x-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-App-red)
![LLM](https://img.shields.io/badge/LLM-Ollama%20%7C%20LLaMA-success)
![Status](https://img.shields.io/badge/Status-Completed-brightgreen)

An **AI-assisted document automation system** that extracts information from reports and **automatically fills DOCX templates** with high accuracy — without modifying the original template structure.

Designed from an **AI / ML engineer’s perspective**, this project combines **rule-based anchoring + LLM reasoning** to reduce hallucinations and improve reliability.

---

## 🚀 Key Features

* Upload **PDF reports** and **DOCX templates**
* Automatically detect all **template placeholders**
* Extract structured data from unstructured reports
* Uses **anchor-based extraction** for critical fields
* LLM-assisted mapping for complex fields
* Manual review before final export
* Generates a **ready-to-download filled template**

---

## 📁 Project Structure

```
Automated-Template-Filling/
│
├── Automate_template_filling/
│   ├── templates/            # DOCX templates with placeholders
│   ├── source_documents/     # Input PDF reports
│   ├── filled_outputs/       # Generated final documents
│
├── main.py                   # Streamlit app & processing pipeline
└── README.md
```

---

## 🧠 High-Level Workflow

```
PDF Reports
     ↓
Text Extraction (pdfplumber)
     ↓
Anchor-Based Data Extraction
     ↓
Placeholder Detection (DOCX)
     ↓
LLM-Assisted Mapping (Ollama / LLaMA)
     ↓
Human Review (Editable Table)
     ↓
Validated Template Output
```

---

## ⚙️ How It Works (Engineer View)

### 1️⃣ Report Text Extraction

* Reads multiple PDF reports
* Cleans headers and noise
* Produces a unified text context

### 2️⃣ Template Understanding

* Scans DOCX templates (paragraphs + tables)
* Detects placeholders like `[FIELD_NAME]`
* No hard-coding of template fields

### 3️⃣ Anchor-Based Extraction (Anti-Hallucination)

Critical fields such as:

* Address of Loss
* Mortgage Company
* Type of Loss

are extracted using **regex anchors**, bypassing the LLM when possible.

This ensures **high accuracy for business-critical fields**.

---

### 4️⃣ LLM-Assisted Mapping

* Remaining fields are filled using an LLM
* Anchors are passed as **strong hints**
* Output is forced into structured JSON
* Temperature kept low for determinism

---

### 5️⃣ Human-in-the-Loop Validation

* Extracted values shown in an editable table
* User can correct values if needed
* Prevents silent automation errors

---

### 6️⃣ Template Filling & Export

* Placeholders replaced **without changing formatting**
* Final DOCX generated
* Ready for download

---

## ▶️ How to Run

### 1. Install dependencies

```bash
pip install streamlit pdfplumber python-docx requests
```

### 2. Start Ollama (local LLM)

```bash
ollama run llama3.2:3b
```

### 3. Run the app

```bash
streamlit run main.py
```

---

## 🧪 Technologies Used

* **Python**
* **Streamlit** (UI)
* **pdfplumber** (PDF text extraction)
* **python-docx** (Template handling)
* **Ollama (LLaMA)** for local LLM inference
* **Regex + Anchors** for deterministic extraction

---

## ✅ Why This Project Is Strong

✔ Real-world document automation use case
✔ Hybrid approach: rules + LLM
✔ Reduced hallucination via anchors
✔ Human-in-the-loop validation
✔ Production-oriented design
✔ Easily extendable to full RAG pipelines

---

## 🧩 Use Cases

* Insurance claim document processing
* Legal & compliance reporting
* Enterprise form automation
* RAG-based document intelligence systems
* AI-assisted back-office automation

---

## 🔮 Future Enhancements

* OCR support for scanned PDFs
* Vector database (RAG) integration
* Confidence scoring per field
* API version for enterprise use
* Multi-template batch processing

---

## 👤 Author

**Nagendra Kumar Ojha**
AI / Machine Learning / Automation Engineer

---

⭐ If you find this project useful, consider giving it a **star** — it really helps!


