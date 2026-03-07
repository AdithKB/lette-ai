import argparse
import sys
from pathlib import Path

from backend.app.db.session import SessionLocal
from backend.app.ingest.importer import import_dataset


def main():
    parser = argparse.ArgumentParser(description="Import proptech test dataset into the database.")
    parser.add_argument(
        "file_path", 
        type=str, 
        help="Path to the JSON dataset file",
        default="proptech-test-data.json",
        nargs="?"
    )
    parser.add_argument(
        "--input",
        type=str,
        help="Path to the JSON dataset file (alias for positional arg)"
    )
    
    args = parser.parse_args()
    file_path_str = args.input or args.file_path
    file_path = Path(file_path_str)
    
    if not file_path.exists():
        print(f"Error: File not found at {file_path}")
        sys.exit(1)
        
    print(f"Importing dataset from {file_path}...")
    
    db = SessionLocal()
    try:
        import_dataset(str(file_path), db)
        print("Import successful!")
    except Exception as e:
        print(f"Import failed: {e}")
        sys.exit(1)
    finally:
        db.close()


if __name__ == "__main__":
    main()
