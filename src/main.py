import argparse
from pathlib import Path
import sys

from src.analysis import analyze_dataframe, read_csv


def print_report(dataset_name: str, result: dict, saved: bool, previous_score: float | None) -> None:
    metrics = result["metrics"]
    issue_totals = {item["issue_type"]: 0 for item in result["issues"]}
    for item in result["issues"]:
        issue_totals[item["issue_type"]] += item["issue_count"]
    line = "=" * 52
    print(f"\n{line}\nAUTOMATED DATA QUALITY & PROFILING SYSTEM\n{line}")
    print(f"Dataset: {dataset_name}\n")
    print(f"Rows: {result['profile']['row_count']:,}")
    print(f"Columns: {result['profile']['column_count']}")
    print("\nDATA QUALITY METRICS\n" + "-" * 52)
    print(f"Completeness:       {metrics['completeness']:.2f}%")
    print(f"Validity:           {metrics['validity']:.2f}%")
    print(f"Uniqueness:         {metrics['uniqueness']:.2f}%")
    print("-" * 52)
    print(f"Overall Score:      {result['overall_score']:.2f} / 100")
    print("\nISSUES\n" + "-" * 52)
    for issue_type, count in sorted(issue_totals.items()):
        if count:
            print(f"{issue_type.replace('_', ' ').title():<30}{count:,}")
    print(f"{'Total issue occurrences':<30}{result['total_issues']:,}")
    print("\nHISTORY\n" + "-" * 52)
    if previous_score is None:
        print("No previous analysis available.")
    else:
        change = result["overall_score"] - previous_score
        print(f"Previous Score: {previous_score:.2f}")
        print(f"Current Score:  {result['overall_score']:.2f}")
        print(f"Change:         {change:+.2f}")
    print("\nResults successfully saved to SQL Server." if saved else "\nResults were not saved (--no-db mode).")
    print(line)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Profile a CSV and store quality results in SQL Server.")
    parser.add_argument("csv_path", nargs="?", default="data/sample_customers.csv")
    parser.add_argument("--no-db", action="store_true", help="Analyze without connecting to SQL Server.")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        df = read_csv(args.csv_path)
        result = analyze_dataframe(df)
        previous_score = None
        saved = False
        if not args.no_db:
            from src.config import DatabaseConfig
            from src.database import get_connection
            from src.repository import QualityRepository

            config = DatabaseConfig.from_env()
            with get_connection(config) as connection:
                repository = QualityRepository(connection)
                _, previous_score = repository.save_analysis(
                    Path(args.csv_path).name,
                    result["profile"]["row_count"],
                    result["profile"]["column_count"],
                    result["overall_score"],
                    result["metrics"],
                    result["issues"],
                )
                saved = True
        print_report(Path(args.csv_path).name, result, saved, previous_score)
        return 0
    except (FileNotFoundError, ValueError, ConnectionError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
