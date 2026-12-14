import sys
from pathlib import Path
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import argparse, json, sys
from src.verdict import run_audit

def main():
    parser = argparse.ArgumentParser(description="Exit consistency audit")
    parser.add_argument("observation", help="Path to JSON file with observation data")
    args = parser.parse_args()
    with open(args.observation, "r", encoding="utf-8") as f:
        data = json.load(f)
    result = run_audit(data)
    json.dump(result, sys.stdout, indent=2)
    sys.stdout.write("\n")
    verdict = result["verdict"]
    exit_code = {"consistent": 0, "inconsistent": 1, "inconclusive": 2}[verdict]
    sys.exit(exit_code)

if __name__ == "__main__":
    main()
