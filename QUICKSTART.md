# Quick Start Guide - PII Detection Service

## 🚀 Get Started in 3 Steps

### Step 1: Build the Docker Container

```bash
docker-compose build
```

⏱️ First build takes 3-5 minutes (downloads dependencies and NLP models)

### Step 2: Prepare Your Data

Your `input.csv` should have this format:

```csv
@timestamp,@message
2024-11-26T14:23:45.123Z,"Your log message here"
2024-11-26T14:24:12.456Z,"Another log message"
```

📝 **Sample file included!** The project includes a sample `input.csv` with test data.

### Step 3: Run Detection

```bash
docker-compose run --rm detector
```

✅ Results will be in `output.log`

## View Results

```bash
# View raw output
cat output.log

# Pretty print with jq
cat output.log | jq '.'

# View only credit card detections
cat output.log | jq 'select(.entity_type == "CREDIT_CARD")'

# Count detections by type
cat output.log | jq -r '.entity_type' | sort | uniq -c | sort -rn
```

## Example Output

```json
{
  "timestamp": "2024-11-26T14:23:45.123Z",
  "entity_type": "CREDIT_CARD",
  "detected_text": "4532-1234-5678-1234",
  "confidence": 0.98,
  "start_pos": 42,
  "end_pos": 61,
  "original_message": "Payment processed successfully for card number 4532-1234-5678-1234"
}
```

## Common Commands

```bash
# Rebuild after code changes
docker-compose build --no-cache

# Process custom input file
docker-compose run --rm -e INPUT_FILE=/data/mylogs.csv -e OUTPUT_FILE=/data/results.log detector

# Change confidence threshold (default: 0.5)
docker-compose run --rm -e MIN_CONFIDENCE=0.7 detector

# Clean up containers
docker-compose down
```

## What Gets Detected?

✅ Credit card numbers  
✅ Email addresses  
✅ Phone numbers  
✅ Social Security Numbers (SSN)  
✅ Person names  
✅ Locations/addresses  
✅ IP addresses  
✅ IBAN codes  
✅ URLs  
✅ Dates and times  

## Need Help?

- 📖 See [README.md](README.md) for detailed documentation
- 🐛 Check the Troubleshooting section in README.md
- 💡 Console output shows processing statistics

## Tips

- **High false positives?** Increase `MIN_CONFIDENCE` to 0.7+
- **Missing detections?** Lower `MIN_CONFIDENCE` to 0.3-0.4
- **Performance**: Processes ~100-500 logs/second depending on message length
- **Privacy**: `output.log` is gitignored by default - contains sensitive data!
