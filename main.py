import streamlit as st
import pdfplumber
from docx import Document
import requests
import re
import json
import io
from typing import List, Dict, Any

# --- CONFIGURATION ---
ST_PAGE_TITLE = "Final Insurance Processor (Anchor Mode)"
DEFAULT_MODEL = "llama3.2:3b"
OLLAMA_URL = "http://localhost:11434/api/generate"

# --- 1. TEXT EXTRACTOR ---
def get_clean_pdf_text(pdf_files) -> str:
    """Reads PDF and removes the Service Provider header."""
    full_text = ""
    for pdf in pdf_files:
        try:
            with pdfplumber.open(pdf) as p:
                for page in p.pages:
                    raw_text = page.extract_text()
                    if not raw_text: continue
                    
                    # Remove Alacrity/Service Provider Header lines
                    lines = raw_text.split('\n')
                    clean_lines = [l for l in lines if "Alacrity" not in l and "BOX 33490" not in l]
                    
                    full_text += "\n".join(clean_lines) + "\n"
        except Exception as e:
            st.error(f"Error reading {pdf.name}: {e}")
    return full_text

# --- 2. TEMPLATE SCANNER ---
def get_all_placeholders(doc: Document) -> List[str]:
    """Finds all tags [TAG]."""
    placeholders = set()
    regex_pattern = r"(\[[^\]]+\])"
    
    def scan(text):
        for m in re.findall(regex_pattern, text):
            placeholders.add(m)

    for para in doc.paragraphs: scan(para.text)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs: scan(para.text)
                    
    return sorted(list(placeholders))

# --- 3. ANCHOR EXTRACTOR (The Fix) ---
def get_anchor_data(text: str) -> Dict[str, str]:
    """
    Manually hunts for specific labels in the PDF to ensure 100% accuracy
    for Address and Mortgage, bypassing the AI if possible.
    """
    data = {}
    
    # Helper to grab text after a label
    def grab_value(label_pattern):
        match = re.search(label_pattern, text, re.IGNORECASE)
        if match:
            # Grab the next 50 chars, stop at newline
            val = match.group(1).strip()
            return val
        return None

    # 1. ADDRESS ANCHOR
    # Looks for "Address of Loss:" or "Risk address"
    addr = grab_value(r"Address of Loss:\s*\n?([^\n]+)")
    if not addr:
        addr = grab_value(r"Risk address\s*\n?([^\n]+)")
    
    # 2. MORTGAGE ANCHOR
    mort = grab_value(r"Mortgage Company:\s*\n?([^\n]+)")
    
    # 3. TOL CODE ANCHOR (Infer from description)
    tol = "N/A"
    if "wind" in text.lower(): tol = "Wind"
    elif "hail" in text.lower(): tol = "Hail"
    elif "water" in text.lower(): tol = "Water"

    if addr: data["ANCHOR_ADDRESS"] = addr
    if mort: data["ANCHOR_MORTGAGE"] = mort
    data["ANCHOR_TOL"] = tol
    
    return data

# --- 4. AI ENGINE ---
def query_llm_final(pdf_text: str, tags: List[str], anchors: Dict[str, str]) -> Dict[str, Any]:
    
    # Pre-fill data with our Anchors if we found them
    empty_json = {tag: "" for tag in tags}
    
    # Context for the AI
    address_hint = anchors.get("ANCHOR_ADDRESS", "Unknown")
    mortgage_hint = anchors.get("ANCHOR_MORTGAGE", "N/A")
    tol_hint = anchors.get("ANCHOR_TOL", "N/A")

    prompt = f"""
    You are an Insurance Data Assistant.
    
    TASK: Fill the JSON below using the REPORT TEXT.
    
    CRITICAL HINTS (Use these if applicable):
    - Risk Address: "{address_hint}"
    - Mortgage Co: "{mortgage_hint}"
    - Type of Loss: "{tol_hint}"
    
    INSTRUCTIONS:
    1. **[INSURED_H_STREET]**: Extract the House Number & Street from the Risk Address above. (e.g., "392 HEATH ST").
    2. **[INSURED_H_CITY]**: Extract City from Risk Address (e.g., "BAXLEY").
    3. **[INSURED_H_ZIP]**: Extract Zip from Risk Address.
    4. **[MORTGAGE_CO]**: Use the Mortgage hint.
    5. **[TOL_CODE]**: Use the Type of Loss hint.
    6. **[DATE_LOSS]**: Find the date. Format: MM/DD/YYYY.
    
    REPORT TEXT:
    {pdf_text[:4000]}
    
    JSON TO FILL:
    {json.dumps(empty_json, indent=2)}
    """
    
    try:
        response = requests.post(OLLAMA_URL, json={
            "model": DEFAULT_MODEL,
            "prompt": prompt,
            "stream": False,
            "format": "json", 
            "options": {"temperature": 0.1}
        }, timeout=45)
        
        if response.status_code == 200:
            raw = response.json().get("response", "")
            match = re.search(r"\{.*\}", raw, re.DOTALL)
            if match:
                return json.loads(match.group(0))
    except Exception as e:
        st.error(f"AI Error: {e}")
        return None

# --- 5. APP ---
def main():
    st.set_page_config(page_title="Anchor Processor", layout="wide")
    st.title("🛡️ Final Insurance Processor")
    st.caption("Anchor Mode: Physically finds 'Address of Loss' to prevent hallucinations.")

    col1, col2 = st.columns(2)
    with col1: template = st.file_uploader("1. Template", type="docx")
    with col2: reports = st.file_uploader("2. Reports", type="pdf", accept_multiple_files=True)

    if st.button("🚀 Process", type="primary"):
        if not template or not reports:
            st.warning("Upload files.")
            return

        # 1. Setup
        doc = Document(template)
        tags = get_all_placeholders(doc)
        st.success(f"Found {len(tags)} tags.")

        # 2. Extract & Anchor
        with st.spinner("Scanning PDFs & Anchoring Data..."):
            pdf_text = get_clean_pdf_text(reports)
            anchors = get_anchor_data(pdf_text)
            
            # Show the anchors found (Debug)
            st.info(f"📍 Anchors Found: Address='{anchors.get('ANCHOR_ADDRESS')}' | TOL='{anchors.get('ANCHOR_TOL')}'")

        # 3. AI Fill
        with st.spinner("🧠 AI Mapping Data..."):
            final_data = query_llm_final(pdf_text, tags, anchors)
            
            if not final_data:
                st.error("AI Failed.")
                return

        # 4. Review
        edited_data = st.data_editor(final_data, use_container_width=True)

        # 5. Save
        for para in doc.paragraphs:
            for k, v in edited_data.items():
                if k in para.text: para.text = para.text.replace(k, str(v))
        
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for para in cell.paragraphs:
                        for k, v in edited_data.items():
                            if k in para.text: para.text = para.text.replace(k, str(v))

        buffer = io.BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        
        st.download_button("⬇️ Download Report", buffer, "Final_Report_Anchored.docx")

if __name__ == "__main__":
    main()