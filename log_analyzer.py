# 1B.P - Production Log Analyzer

import datetime as dt
import sys
from collections import Counter
from pathlib import Path


def analyze_log(path, min_level="INFO"):
    """Analyze a log file and summarize events at or above the minimum level."""

    invalid_lines = []
    level_priority = {"INFO": 1, "WARN": 2, "ERROR": 3}
    level_counts = Counter()
    service_counts = Counter()
    service_error_counts = Counter()

    if min_level not in level_priority:
        raise ValueError("Min-level must be one of 'INFO', 'WARN' or 'ERROR'")

    with open(path, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            try:
                # Validate each event before filtering so malformed lines are still reported.
                parsed_line = parse_log_line(line)
                
                level = parsed_line["level"]
                if level_priority[min_level] > level_priority[level]:
                    continue
                
                update_statistics(parsed_line, level_counts, service_counts, service_error_counts)
            
            except ValueError:
                invalid_lines.append({"line_number": line_number, "raw_line": line.strip("\n")})

    return build_report(invalid_lines, level_counts, service_counts, service_error_counts)
    

def parse_log_line(raw_line):
    """Parse and validate a log line, raising ValueError for invalid input."""

    parts = raw_line.split("|")

    if len(parts) != 4:
        raise ValueError("Invalid number of fields")
    
    raw_timestamp = parts[0].strip()
    timestamp = validate_timestamp(raw_timestamp)

    level = parts[1].strip()
    if level not in ("ERROR", "WARN", "INFO"):
        raise ValueError("Invalid level")

    service = parts[2].strip()
    service = validate_service(service)
    
    message = parts[3].strip()
    if not message:
        raise ValueError("Message cannot be empty.")
    
    return {
        "timestamp": timestamp,
        "level": level,
        "service": service,
        "message": message
        }


def validate_timestamp(raw_timestamp):
    """Validate a timestamp in YYYY-MM-DDTHH:MM:SS format."""

    date = dt.datetime.strptime(
        raw_timestamp,
        "%Y-%m-%dT%H:%M:%S"
        )
    
    formatted_timestamp = date.strftime(
        "%Y-%m-%dT%H:%M:%S"
    )

    if raw_timestamp != formatted_timestamp:
        raise ValueError("Invalid timestamp format")
    
    return formatted_timestamp


def validate_service(service):
    """Validate an uppercase ASCII service name of 2 to 6 characters."""
    
    if not 2 <= len(service) <= 6:
        raise ValueError("Invalid service length")

    for char in service:
        if not "A" <= char <= "Z":
            raise ValueError("Invalid service input")

    return service


def get_top_error_service(service_error_counts):
    """Return the service with the most errors, breaking ties alphabetically."""
    top_error_candidates = []

    if not service_error_counts:
        top_error_service = None
    else:
        max_errors = max(service_error_counts.values())
        
        for service, error_count in service_error_counts.items():
            if error_count == max_errors:
                top_error_candidates.append(service)

        # Break ties alphabetically for deterministic results.
        top_error_service = min(top_error_candidates)

    return top_error_service


def update_statistics(
        event,
        level_counts,
        service_counts,
        service_error_counts
):
    """Update level and service counters for one validated event."""
    
    level_counts[event["level"]] += 1
    service_counts[event["service"]] += 1
        
    if event["level"] == "ERROR":
        service_error_counts[event["service"]] += 1


def build_report(
    invalid_lines,
    level_counts,
    service_counts,
    service_error_counts,
):
    """Build the final analysis report from counters and invalid lines."""
    
    output = {}
    services_report = {}

    output["valid_count"] = sum(level_counts.values())
    output["invalid_count"] = len(invalid_lines)
    output["levels"] = {
        "INFO": level_counts["INFO"],
        "WARN": level_counts["WARN"],
        "ERROR": level_counts["ERROR"]
    }
    for service, total_count in service_counts.items():
        services_report[service] = {"total": total_count, "errors": service_error_counts[service]} 
    
    output["services"] = services_report
    output["top_error_service"] = get_top_error_service(service_error_counts)
    output["invalid_lines"] = invalid_lines

    return output


if __name__ == "__main__":
    
    if len(sys.argv) != 2:
        print("Usage: python log_analyzer.py <path>", file=sys.stderr)
        sys.exit(2)
    
    path = Path(sys.argv[1])
    if not path.exists():
        print("ERROR: File not found", file=sys.stderr)
        sys.exit(1)
    
    if not path.is_file():
        print("ERROR: Path is not a file", file=sys.stderr)
        sys.exit(1)
    
    try:
        analyzed_log = analyze_log(path)
    
    except UnicodeDecodeError:
        print("ERROR: Cannot decode file as UTF-8", file=sys.stderr)
        sys.exit(1)
    
    except OSError:
        print("ERROR: Cannot read file", file=sys.stderr)
        sys.exit(1)
        
    valids = analyzed_log["valid_count"]
    invalids = analyzed_log["invalid_count"]
    infos = analyzed_log["levels"]["INFO"]
    warns = analyzed_log["levels"]["WARN"]
    errors = analyzed_log["levels"]["ERROR"]
    top_errors = analyzed_log["top_error_service"]
    
    print('LOG ANALYZER')
    print(f"Valid Events: {valids}")
    print(f"Invalid Events: {invalids}")
    print(f"INFO: {infos}")
    print(f"WARN: {warns}")
    print(f"ERROR: {errors}")
    print(f"Top Error Service: {top_errors}")
    
    