# Usage Examples - PII Detection Service

## Basic Usage

### Example 1: Run with Default Settings

```bash
# Build the container (first time only)
docker-compose build

# Run detection on input.csv
docker-compose run --rm detector
```

**Expected Output:**
```
2024-11-26 22:10:00 - INFO - PII Detection Service - Starting
2024-11-26 22:10:00 - INFO - Configuration:
2024-11-26 22:10:00 - INFO -   Input file: /data/input.csv
2024-11-26 22:10:00 - INFO -   Output file: /data/output.log
2024-11-26 22:10:00 - INFO -   Minimum confidence: 0.5
2024-11-26 22:10:00 - INFO -   Language: en
2024-11-26 22:10:05 - INFO - Initializing PII Detector
2024-11-26 22:10:08 - INFO - Analyzer initialized successfully
2024-11-26 22:10:08 - INFO - Supported entity types: CREDIT_CARD, EMAIL_ADDRESS, PHONE_NUMBER, ...
2024-11-26 22:10:08 - INFO - Starting processing: /data/input.csv -> /data/output.log
2024-11-26 22:10:08 - INFO - Reading CSV file...
2024-11-26 22:10:08 - INFO - Found 20 log entries
2024-11-26 22:10:12 - INFO - ============================================================
2024-11-26 22:10:12 - INFO - PROCESSING COMPLETE
2024-11-26 22:10:12 - INFO - ============================================================
2024-11-26 22:10:12 - INFO - Total logs processed: 20
2024-11-26 22:10:12 - INFO - Logs with PII detected: 15
2024-11-26 22:10:12 - INFO - Total PII detections: 42
2024-11-26 22:10:12 - INFO - Processing time: 3.45 seconds
2024-11-26 22:10:12 - INFO - Processing rate: 5.80 logs/second
2024-11-26 22:10:12 - INFO - 
2024-11-26 22:10:12 - INFO - Detections by type:
2024-11-26 22:10:12 - INFO -   EMAIL_ADDRESS: 12
2024-11-26 22:10:12 - INFO -   CREDIT_CARD: 8
2024-11-26 22:10:12 - INFO -   PHONE_NUMBER: 7
2024-11-26 22:10:12 - INFO -   PERSON: 6
2024-11-26 22:10:12 - INFO -   US_SSN: 4
2024-11-26 22:10:12 - INFO -   IP_ADDRESS: 3
2024-11-26 22:10:12 - INFO -   LOCATION: 2
```

## Advanced Usage

### Example 2: Custom Confidence Threshold

```bash
# Higher confidence (fewer false positives)
docker-compose run --rm -e MIN_CONFIDENCE=0.8 detector

# Lower confidence (catch more potential PII)
docker-compose run --rm -e MIN_CONFIDENCE=0.3 detector
```

### Example 3: Custom Input/Output Files

```bash
# Process different files
docker-compose run --rm \
  -e INPUT_FILE=/data/logs_production.csv \
  -e OUTPUT_FILE=/data/pii_detections.log \
  detector
```

### Example 4: Batch Processing Multiple Files

```bash
#!/bin/bash
# Process multiple CSV files

for file in logs_*.csv; do
  echo "Processing $file..."
  docker-compose run --rm \
    -e INPUT_FILE=/data/$file \
    -e OUTPUT_FILE=/data/output_${file%.csv}.log \
    detector
done
```

## Working with Output

### Example 5: View All Detections

```bash
# Raw output
cat output.log

# Pretty print with jq
cat output.log | jq '.'

# Color output with jq
cat output.log | jq -C '.' | less -R
```

### Example 6: Filter by Entity Type

```bash
# Only credit cards
cat output.log | jq 'select(.entity_type == "CREDIT_CARD")'

# Only emails
cat output.log | jq 'select(.entity_type == "EMAIL_ADDRESS")'

# Only high confidence detections
cat output.log | jq 'select(.confidence > 0.9)'
```

### Example 7: Statistics and Analysis

```bash
# Count detections by type
cat output.log | jq -r '.entity_type' | sort | uniq -c | sort -rn

# Count total detections
cat output.log | wc -l

# Get unique PII values detected
cat output.log | jq -r '.detected_text' | sort -u

# Find logs with multiple PII types
cat output.log | jq -r '.original_message' | sort | uniq -c | sort -rn | head -10
```

### Example 8: Export to CSV

```bash
# Convert JSON Lines to CSV
cat output.log | jq -r '[.timestamp, .entity_type, .detected_text, .confidence] | @csv' > detections.csv

# With headers
echo "timestamp,entity_type,detected_text,confidence" > detections.csv
cat output.log | jq -r '[.timestamp, .entity_type, .detected_text, .confidence] | @csv' >> detections.csv
```

## Real-World Scenarios

### Scenario 1: CloudWatch Logs Analysis

```bash
# 1. Export CloudWatch logs to CSV with AWS CLI
aws logs filter-log-events \
  --log-group-name /aws/lambda/my-function \
  --start-time 1700000000000 \
  --query 'events[*].[timestamp,message]' \
  --output text | \
  awk 'BEGIN {print "@timestamp,@message"} {print $1","$2}' > input.csv

# 2. Run PII detection
docker-compose run --rm detector

# 3. Analyze results
cat output.log | jq 'select(.entity_type == "CREDIT_CARD")' | wc -l
```

### Scenario 2: Compliance Audit

```bash
# Generate audit report
echo "PII Detection Audit Report - $(date)" > audit_report.txt
echo "=================================" >> audit_report.txt
echo "" >> audit_report.txt

# Count by type
echo "Detections by Type:" >> audit_report.txt
cat output.log | jq -r '.entity_type' | sort | uniq -c | sort -rn >> audit_report.txt

echo "" >> audit_report.txt

# High risk items (credit cards, SSN)
echo "High Risk PII Detections:" >> audit_report.txt
cat output.log | jq 'select(.entity_type == "CREDIT_CARD" or .entity_type == "US_SSN")' | \
  jq -r '"\(.timestamp) - \(.entity_type) detected in: \(.original_message | .[0:50])..."' >> audit_report.txt

cat audit_report.txt
```

### Scenario 3: Data Masking Preparation

```bash
# Identify logs that need masking
cat output.log | jq -r '.original_message' | sort -u > logs_to_mask.txt

# Create masking report with positions
cat output.log | jq '{message: .original_message, pii: [{type: .entity_type, start: .start_pos, end: .end_pos, text: .detected_text}]}' | \
  jq -s 'group_by(.message) | map({message: .[0].message, pii_items: map(.pii) | add})' > masking_instructions.json
```

## Troubleshooting Examples

### Example: Validate Input File

```bash
# Check CSV structure
head -1 input.csv

# Should output: @timestamp,@message

# Check line count
wc -l input.csv

# Verify no empty messages
awk -F',' 'NF<2 || $2==""' input.csv
```

### Example: Debug Low Detection Rate

```bash
# Try lower confidence
docker-compose run --rm -e MIN_CONFIDENCE=0.3 detector

# Check a sample message manually
echo "Test message with email: test@example.com" > test.csv
echo "@timestamp,@message" > test_input.csv
echo "2024-01-01T00:00:00Z,\"Test message with email: test@example.com\"" >> test_input.csv

docker-compose run --rm -e INPUT_FILE=/data/test_input.csv -e OUTPUT_FILE=/data/test_output.log detector
cat test_output.log
```

## Integration Examples

### Example: Python Script Integration

```python
import subprocess
import json

def detect_pii_in_logs(input_file, output_file):
    """Run PII detection and return results"""
    # Run docker container
    subprocess.run([
        'docker-compose', 'run', '--rm',
        '-e', f'INPUT_FILE=/data/{input_file}',
        '-e', f'OUTPUT_FILE=/data/{output_file}',
        'detector'
    ])
    
    # Parse results
    detections = []
    with open(output_file, 'r') as f:
        for line in f:
            detections.append(json.loads(line))
    
    return detections

# Usage
results = detect_pii_in_logs('input.csv', 'output.log')
print(f"Found {len(results)} PII detections")

# Group by type
from collections import Counter
type_counts = Counter(d['entity_type'] for d in results)
print("Detections by type:", dict(type_counts))
```

### Example: Shell Script Workflow

```bash
#!/bin/bash
# automated_pii_scan.sh

set -e

INPUT_DIR="./logs"
OUTPUT_DIR="./results"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

mkdir -p "$OUTPUT_DIR"

echo "Starting PII detection scan..."

for csv_file in "$INPUT_DIR"/*.csv; do
    filename=$(basename "$csv_file" .csv)
    output_file="$OUTPUT_DIR/${filename}_detections_${TIMESTAMP}.log"
    
    echo "Processing: $csv_file"
    
    docker-compose run --rm \
        -e INPUT_FILE="/data/$csv_file" \
        -e OUTPUT_FILE="/data/$output_file" \
        detector
    
    # Count detections
    detection_count=$(wc -l < "$output_file")
    echo "  Found $detection_count detections"
done

echo "Scan complete! Results in $OUTPUT_DIR"
```

## Performance Optimization

### Example: Process Large Files Efficiently

```bash
# Split large CSV into chunks
split -l 10000 large_input.csv chunk_ -a 3 --additional-suffix=.csv

# Process in parallel
for chunk in chunk_*.csv; do
    docker-compose run --rm \
        -e INPUT_FILE=/data/$chunk \
        -e OUTPUT_FILE=/data/output_$chunk \
        detector &
done
wait

# Combine results
cat output_chunk_*.csv > final_output.log
```

## Tips and Best Practices

1. **For production logs**: Start with `MIN_CONFIDENCE=0.6`
2. **For compliance audits**: Use `MIN_CONFIDENCE=0.8` for high precision
3. **For discovery**: Use `MIN_CONFIDENCE=0.3` to find all potential PII
4. **Large files**: Process in batches of 10,000-50,000 logs
5. **Regular scans**: Schedule with cron or CI/CD pipeline
6. **Archive results**: Keep output.log files for compliance documentation

## Quick Reference

```bash
# Build
docker-compose build

# Run with defaults
docker-compose run --rm detector

# High confidence
docker-compose run --rm -e MIN_CONFIDENCE=0.8 detector

# Custom files
docker-compose run --rm -e INPUT_FILE=/data/mylogs.csv detector

# View results
cat output.log | jq '.'

# Filter credit cards
cat output.log | jq 'select(.entity_type == "CREDIT_CARD")'

# Count by type
cat output.log | jq -r '.entity_type' | sort | uniq -c

# Clean up
docker-compose down
```
