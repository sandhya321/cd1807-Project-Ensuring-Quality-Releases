import csv
import sys


def main(paths):
    for path in paths:
        failures = 0
        samples = 0
        with open(path, newline="", encoding="utf-8") as results_file:
            reader = csv.DictReader(results_file)
            if not reader.fieldnames or "success" not in reader.fieldnames:
                raise ValueError(f"{path} does not contain a JMeter success column")

            for result in reader:
                samples += 1
                if result["success"].strip().lower() != "true":
                    failures += 1

        if samples == 0:
            raise ValueError(f"{path} contains no JMeter samples")

        error_rate = failures / samples
        print(f"{path}: JMeter sample error rate: {failures}/{samples} ({error_rate:.2%})")
        if error_rate > 0.10:
            raise SystemExit(f"{path} has an error rate above 10%")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("Usage: check_error_rate.py <results.jtl> [<results.jtl> ...]")
    main(sys.argv[1:])
