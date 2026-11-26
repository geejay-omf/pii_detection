# PII Detection Service

A Docker-based service using **Microsoft Presidio** to detect Personally Identifiable Information (PII) and credit card data in CloudWatch logs supplied as CSV files.

## Features

- 🔍 **Comprehensive PII Detection**: Detects credit cards, emails, SSN, phone numbers, names, addresses, IP addresses, and more
- 🎯 **High Accuracy**: Uses both pattern matching and NLP models with confidence scoring
- 🐳 **Docker-based**: Easy setup with isolated environment
- 📊 **CSV Output**: Clean CSV format for easy analysis in Excel or other tools
- 📈 **Processing Statistics**: Detailed summary with detection counts and performance metrics
- ⚙️ **Configurable**: Enable/disable specific PII types, adjustable confidence thresholds
- 🔧 **Flexible**: Configure which PII types to detect via simple CSV config file

## Supported PII Types

The service can detect 29+ entity types, including:

### Financial
- **CREDIT_CARD** - Credit card numbers (with Luhn algorithm validation)
- **IBAN_CODE** - International Bank Account Numbers
- **US_BANK_NUMBER** - US bank account numbers
- **CRYPTO** - Cryptocurrency addresses

### Personal Identifiers
- **US_SSN** - US Social Security Numbers
- **US_DRIVER_LICENSE** - US driver's license numbers
- **US_PASSPORT** - US passport numbers
- **UK_NHS** - UK NHS numbers
- **AU_TFN**, **AU_ACN**, **AU_MEDICARE** - Australian IDs
- **IN_PAN**, **IN_AADHAAR** - Indian identification numbers
- **SG_NRIC_FIN** - Singapore NRIC/FIN

### Contact & Personal Information
- **EMAIL_ADDRESS** - Email addresses
- **PHONE_NUMBER** - Phone numbers (various formats)
- **PERSON** - Person names
- **LOCATION** - Geographic locations
- **ORGANIZATION** - Organization names
- **IP_ADDRESS** - IP addresses (IPv4 and IPv6)
- **URL** - Web URLs
- **DATE_TIME** - Date and time information

### Medical & Other
- **MEDICAL_LICENSE** - Medical license numbers
- **NRP** - Nationalities, religious or political groups
- **AGE** - Age values

**All entity types can be enabled/disabled via configuration!**

## Prerequisites

- **Docker** and **Docker Compose** installed on your system
  - [Install Docker Desktop](https://www.docker.com/products/docker-desktop/)
  - Verify installation: `docker --version` and `docker-compose --version`

## Project Structure

```
pii_detection/
├── src/
│   └── detector.py              # Main PII detection script
├── input.csv                     # Input CloudWatch logs (you provide this)
├── pii_detections.csv            # Detection results (generated)
├── pii_config.csv                # PII entity configuration (enable/disable types)
├── requirements.txt              # Python dependencies
├── Dockerfile                    # Docker container definition
├── docker-compose.yml            # Docker orchestration
└── README.md                     # This file
```

## Quick Start

### 1. Prepare Your Input File

Create an `input.csv` file in the project root with the following structure:

```csv
@timestamp,@message
2024-11-26T14:23:45.123Z,"Payment processed with card 4532-1234-5678-1234"
2024-11-26T14:24:12.456Z,"User registered with email user@example.com"
2024-11-26T14:25:33.789Z,"Customer John Doe called from 555-123-4567"
2024-11-26T14:26:01.234Z,"Normal log message with no PII"
```

**Required columns:**
- `@timestamp` - Timestamp of the log entry
- `@message` - The log message content to analyze

### 2. Configure PII Types (Optional)

Edit `pii_config.csv` to enable/disable specific PII types:

```csv
field_name,status
CREDIT_CARD,enabled      # Will detect credit cards
EMAIL_ADDRESS,enabled    # Will detect emails
PHONE_NUMBER,disabled    # Will NOT detect phone numbers
IP_ADDRESS,disabled      # Will NOT detect IPs
PERSON,enabled           # Will detect person names
...
```

**Default behavior:** If you don't modify this file, commonly used PII types are already enabled.

### 3. Build the Docker Container

```bash
docker-compose build
```

**Note:** The first build will take several minutes as it downloads:
- Python packages (~100MB)
- Spacy NLP model (~500MB)

Subsequent builds will be much faster.

### 4. Run PII Detection

```bash
docker-compose run --rm detector
```

This will:
- Read `input.csv` from your project directory
- Apply configuration from `pii_config.csv`
- Analyze each log message for enabled PII types
- Write detections to `pii_detections.csv`
- Display processing statistics in the console

### 5. View Results

Open the CSV file:

```bash
# View in terminal
cat pii_detections.csv

# Or open in Excel/Numbers/Google Sheets
open pii_detections.csv
```

## Output Format

The `pii_detections.csv` file contains:

```csv
timestamp,entity_type,detected_text,confidence,start_pos,end_pos,original_message
2024-11-26T14:23:45.123Z,CREDIT_CARD,4532-1234-5678-1234,0.98,27,46,"Payment processed with card 4532-1234-5678-1234"
2024-11-26T14:24:12.456Z,EMAIL_ADDRESS,user@example.com,0.95,24,40,"User registered with email user@example.com"
2024-11-26T14:25:33.789Z,PERSON,John Doe,0.85,9,17,"Customer John Doe called from 555-123-4567"
2024-11-26T14:25:33.789Z,PHONE_NUMBER,555-123-4567,0.75,30,42,"Customer John Doe called from 555-123-4567"
```

**Columns:**
- `timestamp` - Original log timestamp
- `entity_type` - Type of PII detected (CREDIT_CARD, EMAIL_ADDRESS, etc.)
- `detected_text` - The actual PII text found
- `confidence` - Detection confidence score (0.0 to 1.0)
- `start_pos` - Starting character position in message
- `end_pos` - Ending character position in message
- `original_message` - Full original log message

## Configuration

### PII Type Configuration (`pii_config.csv`)

Control which PII types to detect by editing the config file:

```csv
field_name,status
CREDIT_CARD,enabled      # Detect credit cards
EMAIL_ADDRESS,enabled    # Detect emails
PHONE_NUMBER,enabled     # Detect phone numbers
US_SSN,enabled           # Detect SSN
PERSON,enabled           # Detect person names
LOCATION,disabled        # Skip location detection
DATE_TIME,disabled       # Skip date/time detection
IP_ADDRESS,disabled      # Skip IP addresses
URL,disabled             # Skip URLs
...
```

**Benefits of selective detection:**
- ✅ Faster processing (fewer entity types to check)
- ✅ Reduced false positives
- ✅ Focused results (only what matters for your use case)
- ✅ Lower storage requirements

**Example:** Only detecting financial data:
```csv
field_name,status
CREDIT_CARD,enabled
IBAN_CODE,enabled
US_BANK_NUMBER,enabled
# Set all others to disabled
```

### Environment Variables

You can customize behavior in `docker-compose.yml`:

```yaml
environment:
  - INPUT_FILE=/data/input.csv              # Input CSV file path
  - OUTPUT_FILE=/data/pii_detections.csv    # Output CSV file path
  - MIN_CONFIDENCE=0.5                       # Minimum confidence threshold (0.0-1.0)
  - LANGUAGE=en                              # Language code
  - CONFIG_FILE=/data/pii_config.csv        # PII configuration file path
```

**Confidence Threshold:**
- `0.3-0.5`: More detections, may include false positives
- `0.5-0.7`: Balanced (recommended for most use cases)
- `0.7-1.0`: High precision, may miss some valid detections

## Advanced Usage

### Process Multiple Files

```bash
# Process different input files
docker-compose run --rm -e INPUT_FILE=/data/logs_batch1.csv -e OUTPUT_FILE=/data/results_batch1.csv detector
docker-compose run --rm -e INPUT_FILE=/data/logs_batch2.csv -e OUTPUT_FILE=/data/results_batch2.csv detector
```

### Use Different Confidence Thresholds

```bash
# High confidence (fewer false positives)
docker-compose run --rm -e MIN_CONFIDENCE=0.8 detector

# Lower confidence (catch more potential PII)
docker-compose run --rm -e MIN_CONFIDENCE=0.3 detector
```

### Filter Results in CSV

```bash
# Filter by entity type (using awk)
awk -F',' '$2=="CREDIT_CARD"' pii_detections.csv > credit_cards_only.csv

# Filter by high confidence
awk -F',' '$4 > 0.8' pii_detections.csv > high_confidence.csv
```

## Processing Statistics

After completion, the service displays comprehensive statistics:

```
============================================================
PROCESSING COMPLETE
============================================================
Total logs processed: 1000
Logs with PII detected: 234
Total PII detections: 456
Processing time: 12.34 seconds
Processing rate: 81.04 logs/second

Detections by type:
  CREDIT_CARD: 45
  EMAIL_ADDRESS: 123
  PHONE_NUMBER: 89
  PERSON: 156
  IP_ADDRESS: 43
============================================================
```

## Troubleshooting

### Input file not found

**Error:** `Input file not found: input.csv`

**Solution:** Ensure `input.csv` exists in the project root directory before running the detector.

### Invalid CSV structure

**Error:** `CSV must contain '@timestamp' and '@message' columns`

**Solution:** Verify your CSV has the required column headers. Column names are case-sensitive and must match exactly.

### Docker build fails

**Error:** Network timeout during build

**Solution:** 
1. Check your internet connection
2. Retry the build: `docker-compose build --no-cache`
3. If behind a proxy, configure Docker proxy settings

### No PII detected

**Issue:** CSV file is empty or has only headers

**Possible causes:**
1. All log messages are below the confidence threshold
2. Input CSV has no actual text messages
3. Messages contain no detectable PII
4. PII types are disabled in `pii_config.csv`

**Solution:** 
- Lower the `MIN_CONFIDENCE` threshold
- Check the console output for processing statistics
- Verify input data contains actual text messages
- Review `pii_config.csv` and enable relevant entity types

### Permission denied errors

**Error:** `Permission denied` when writing CSV

**Solution:** Ensure the project directory has write permissions:
```bash
chmod -R 755 .
```

### Config file not being used

**Issue:** Configuration changes not reflected in results

**Solution:**
- Verify `pii_config.csv` exists in project root
- Check file format (CSV with `field_name,status` columns)
- Rebuild Docker container: `docker-compose build`
- Check console logs for "Configuration loaded" message

## Performance

- **Processing speed**: Approximately 10-100 logs/second (depending on message length, enabled PII types, and system resources)
- **First run**: Downloads Spacy model (~500MB), subsequent runs are faster
- **Memory usage**: ~1-2GB RAM during processing
- **CPU usage**: Benefits from multi-core processors
- **Optimization**: Disable unnecessary PII types in config for faster processing

## Example Workflows

### Financial Audit

```bash
# 1. Configure for financial data only
# Edit pii_config.csv:
#   CREDIT_CARD,enabled
#   IBAN_CODE,enabled
#   US_BANK_NUMBER,enabled
#   (all others disabled)

# 2. Run detection
docker-compose run --rm detector

# 3. Review financial data detections
open pii_detections.csv
```

### Privacy Compliance Check

```bash
# 1. Configure for personal identifiers
# Edit pii_config.csv:
#   PERSON,enabled
#   EMAIL_ADDRESS,enabled
#   PHONE_NUMBER,enabled
#   US_SSN,enabled
#   (disable technical data like IP, URL)

# 2. Run with high confidence
docker-compose run --rm -e MIN_CONFIDENCE=0.7 detector

# 3. Generate compliance report
# Count by type, review detections
```

### Security Scan

```bash
# 1. Enable all identifier types
# Edit pii_config.csv: enable all entity types

# 2. Run detection
docker-compose run --rm detector

# 3. Identify high-risk items
awk -F',' '$2=="CREDIT_CARD" || $2=="US_SSN"' pii_detections.csv
```

## Security Notes

- **Sensitive Data**: The `pii_detections.csv` contains detected PII. Handle with care!
- **Data Retention**: Consider encrypting output files or deleting after processing
- **Git**: By default, `pii_detections.csv` and `output.log` are in `.gitignore` to prevent accidental commits
- **Compliance**: Ensure your use complies with GDPR, CCPA, and other privacy regulations
- **Local Processing**: All detection happens locally - no data is sent to external services

## Technical Details

### Microsoft Presidio

Presidio is an open-source data protection and anonymization SDK developed by Microsoft. It provides:
- Pre-built PII recognizers for common entity types
- NLP-based context-aware detection using Spacy
- Pattern matching with regex
- Confidence scoring for all detections
- Multi-language support (this service uses English)

### Credit Card Validation

Credit card detection includes:
- Pattern matching for common formats (Visa, MasterCard, Amex, Discover, etc.)
- Luhn algorithm validation (checksum)
- Support for various separators (hyphens, spaces, none)

### NLP Model

The service uses Spacy's `en_core_web_lg` model:
- Large English language model
- Named Entity Recognition (NER) for PERSON, LOCATION, ORGANIZATION
- Trained on web text
- ~500MB download size (cached after first run)

## Configuration Files Reference

### pii_config.csv Format

```csv
field_name,status
CREDIT_CARD,enabled|disabled
EMAIL_ADDRESS,enabled|disabled
...
```

**All supported field names:**
- CREDIT_CARD, EMAIL_ADDRESS, PHONE_NUMBER, US_SSN, PERSON, LOCATION
- DATE_TIME, IP_ADDRESS, URL, IBAN_CODE, US_BANK_NUMBER
- US_DRIVER_LICENSE, US_PASSPORT, US_ITIN, UK_NHS
- AU_ABN, AU_ACN, AU_TFN, AU_MEDICARE
- IN_PAN, IN_AADHAAR, IN_VEHICLE_REGISTRATION, SG_NRIC_FIN
- CRYPTO, MEDICAL_LICENSE, NRP, ORGANIZATION, AGE, ID

See `CONFIG_GUIDE.md` for detailed descriptions of each entity type.

## Additional Documentation

- **CONFIG_GUIDE.md** - Complete configuration guide with all entity type descriptions
- **QUICK_CONFIG_REFERENCE.md** - Quick reference for configuration
- **PROJECT_SUMMARY.md** - Technical implementation details
- **USAGE_EXAMPLES.md** - Additional usage examples and scripts

## Support & Resources

- **Microsoft Presidio**: https://microsoft.github.io/presidio/
- **Spacy NLP**: https://spacy.io/
- **Docker Documentation**: https://docs.docker.com/

## License

This project uses open-source components:
- Microsoft Presidio: MIT License
- Spacy: MIT License

## Changelog

### Version 2.0.0
- **Changed**: Output now directly to CSV format (no conversion needed)
- **Added**: PII entity type configuration via `pii_config.csv`
- **Added**: Enable/disable any of 29 PII types
- **Improved**: Simplified workflow (no separate conversion step)

### Version 1.0.0
- Initial release
- Docker-based deployment
- Support for all Presidio entity types
- JSON Lines output format with CSV conversion
- Comprehensive logging and statistics
- CloudWatch CSV format support
