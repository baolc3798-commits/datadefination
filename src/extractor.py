import os
import pandas as pd
from docx import Document
from openpyxl import load_workbook
from typing import Dict, Any

def extract_docx_content(filepath: str) -> Dict[str, Any]:
    """
    Extracts text content and metadata from a Word document (.docx).
    """
    try:
        doc = Document(filepath)
        full_text = []

        # Extract paragraphs
        for para in doc.paragraphs:
            if para.text.strip():
                full_text.append(para.text.strip())

        # Extract tables
        for table in doc.tables:
            table_data = []
            for row in table.rows:
                row_data = [cell.text.strip() for cell in row.cells]
                table_data.append(" | ".join(row_data))
            full_text.append("\nTable:\n" + "\n".join(table_data))

        content = "\n".join(full_text)

        # Extract metadata
        core_props = doc.core_properties
        last_modified_by = core_props.last_modified_by or "Unknown"

        return {
            "content": content,
            "metadata": {
                "filename": os.path.basename(filepath),
                "last_save_by": last_modified_by,
                "file_type": "docx"
            }
        }
    except Exception as e:
        print(f"Error processing {filepath}: {e}")
        return {"content": "", "metadata": {"filename": os.path.basename(filepath), "error": str(e)}}

def extract_xlsx_content(filepath: str, max_rows: int = 50) -> Dict[str, Any]:
    """
    Extracts content and metadata from an Excel file (.xlsx).
    """
    try:
        # Load workbook for metadata
        wb = load_workbook(filepath, read_only=True)
        props = wb.properties
        last_modified_by = props.lastModifiedBy or "Unknown"
        wb.close()

        # Read content with pandas
        # Read all sheets to give context
        xls = pd.ExcelFile(filepath)
        text_parts = []

        for sheet_name in xls.sheet_names:
            df = pd.read_excel(xls, sheet_name=sheet_name, nrows=max_rows)
            # Convert to markdown or CSV string
            csv_string = df.to_csv(index=False)
            text_parts.append(f"Sheet: {sheet_name}\n{csv_string}")

        content = "\n\n".join(text_parts)

        return {
            "content": content,
            "metadata": {
                "filename": os.path.basename(filepath),
                "last_save_by": last_modified_by,
                "file_type": "xlsx"
            }
        }
    except Exception as e:
        print(f"Error processing {filepath}: {e}")
        return {"content": "", "metadata": {"filename": os.path.basename(filepath), "error": str(e)}}

def extract_content(filepath: str) -> Dict[str, Any]:
    """
    Dispatcher function to handle different file types.
    """
    ext = os.path.splitext(filepath)[1].lower()
    if ext == ".docx":
        return extract_docx_content(filepath)
    elif ext == ".xlsx":
        return extract_xlsx_content(filepath)
    else:
        return {"content": "", "metadata": {"filename": os.path.basename(filepath), "error": "Unsupported file type"}}
