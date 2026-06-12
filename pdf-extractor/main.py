import argparse
import json
import sys
from pathlib import Path
from tiger_extractor import extract


def process_file(pdf_path: Path, output_dir: Path) -> None:
    data = extract(str(pdf_path))
    out_path = output_dir / (pdf_path.stem + ".json")
    out_path.write_text(json.dumps(data, indent=2))
    period = data.get("period", {})
    print(f"{pdf_path.name}  {period.get('start', '?')} -> {period.get('end', '?')}  =>  {out_path}")


def main():
    parser = argparse.ArgumentParser(description="Extract tables from Tiger PDF statements")
    parser.add_argument("input", help="PDF file or directory of PDF files")
    args = parser.parse_args()

    input_path = Path(args.input)

    if input_path.is_dir():
        pdfs = sorted(input_path.glob("*.pdf"))
        if not pdfs:
            print(f"No PDF files found in {input_path}", file=sys.stderr)
            sys.exit(1)
        print(f"Processing {len(pdfs)} file(s) -> {input_path}")
        for pdf in pdfs:
            process_file(pdf, input_path)
    elif input_path.is_file():
        process_file(input_path, input_path.parent)
    else:
        print(f"Error: {input_path} is not a file or directory", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
