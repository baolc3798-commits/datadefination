import argparse
import os
import glob
from typing import List, Dict, Any

from src.extractor import extract_content
from src.llm_processor import LLMProcessor
from src.exporter import save_to_csv

def main():
    parser = argparse.ArgumentParser(description="Document Classification and Extraction Pipeline")
    parser.add_argument("--input_dir", type=str, required=True, help="Directory containing documents (.docx, .xlsx)")
    parser.add_argument("--output_file", type=str, required=True, help="Path to save the CSV report")
    parser.add_argument("--model_name", type=str, default="vistral", help="Name of the LLM model to use (default: vistral)")
    parser.add_argument("--base_url", type=str, default="http://localhost:11434/v1", help="Base URL of the local LLM server (default: http://localhost:11434/v1)")
    parser.add_argument("--mock", action="store_true", help="Use mock LLM for testing")

    args = parser.parse_args()

    input_dir = args.input_dir
    if not os.path.exists(input_dir):
        print(f"Error: Directory '{input_dir}' not found.")
        return

    # Initialize LLM Processor
    print(f"Initializing LLM Processor (Model: {args.model_name}, Mock: {args.mock})...")
    processor = LLMProcessor(
        model_name=args.model_name,
        base_url=args.base_url,
        use_mock=args.mock
    )

    # Find files
    files = glob.glob(os.path.join(input_dir, "**/*.*"), recursive=True)
    supported_exts = {".docx", ".xlsx"}
    valid_files = [f for f in files if os.path.splitext(f)[1].lower() in supported_exts]

    print(f"Found {len(valid_files)} documents to process.")

    all_results: List[Dict[str, Any]] = []

    for filepath in valid_files:
        print(f"Processing: {filepath}")
        try:
            # Step 1: Extract Content & Metadata
            doc_data = extract_content(filepath)
            content = doc_data["content"]
            metadata = doc_data["metadata"]

            if not content:
                print(f"  Warning: No content extracted from {filepath}")
                continue

            # Step 2: AI Analysis
            analysis = processor.process_document(content)

            # Step 3: Combine & Flatten
            tags_str = ", ".join(analysis.tags)

            for item in analysis.extracted_info:
                row = {
                    "filename": metadata.get("filename", ""),
                    "last_save_by": metadata.get("last_save_by", ""),
                    "tags": tags_str,
                    "keyword": item.keyword,
                    "reason": item.reason,
                    "score": item.score,
                    "file_path": filepath # Optional: keep full path for reference
                }
                all_results.append(row)

            print(f"  Extracted {len(analysis.extracted_info)} keywords.")

        except Exception as e:
            print(f"  Error processing file {filepath}: {e}")

    # Step 4: Export
    if all_results:
        save_to_csv(all_results, args.output_file)
        print(f"Done! Results saved to {args.output_file}")
    else:
        print("No results to save.")

if __name__ == "__main__":
    main()
