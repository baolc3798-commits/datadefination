import pandas as pd
from typing import List, Dict, Any

def save_to_csv(data: List[Dict[str, Any]], output_file: str):
    """
    Saves the list of dictionaries to a CSV file.
    """
    if not data:
        print("No data to save.")
        return

    df = pd.DataFrame(data)

    # Reorder columns if possible to match user requirement
    # keyword, reason, score, filename, tags, last_save_by
    desired_order = ["keyword", "reason", "score", "filename", "tags", "last_save_by"]

    # Ensure all columns exist
    for col in desired_order:
        if col not in df.columns:
            df[col] = ""

    # Reorder and keep other columns if any
    cols = desired_order + [c for c in df.columns if c not in desired_order]
    df = df[cols]

    try:
        df.to_csv(output_file, index=False, encoding='utf-8-sig')
        print(f"Successfully saved to {output_file}")
    except Exception as e:
        print(f"Error saving to CSV: {e}")
