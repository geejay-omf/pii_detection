# PII Configuration Guide

## Overview

The PII Detection Service now supports a **CSV configuration file** that allows you to enable/disable specific PII entity types. Only entities marked as `enabled` will be detected.

## Configuration File

### Location
`pii_config.csv` (in project root)

### Format
```csv
field_name,status
CREDIT_CARD,enabled
EMAIL_ADDRESS,disabled
...
```

### Columns
- **field_name**: The PII entity type (must match Presidio entity names)
- **status**: Either `enabled` or `disabled`

## Supported Entity Types

### Financial Information
| Entity Type | Description | Example |
|------------|-------------|---------|
| `CREDIT_CARD` | Credit card numbers | 4532-1234-5678-9876 |
| `IBAN_CODE` | International Bank Account Numbers | GB82 WEST 1234 5698 7654 32 |
| `US_BANK_NUMBER` | US bank account numbers | 123456789 |
| `CRYPTO` | Cryptocurrency addresses | 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa |

### Personal Identification
| Entity Type | Description | Example |
|------------|-------------|---------|
| `US_SSN` | US Social Security Number | 123-45-6789 |
| `US_DRIVER_LICENSE` | US driver's license | D1234567 |
| `US_PASSPORT` | US passport number | 123456789 |
| `US_ITIN` | US Individual Taxpayer ID | 912-34-5678 |
| `UK_NHS` | UK NHS number | 401 023 2137 |
| `SG_NRIC_FIN` | Singapore NRIC/FIN | S1234567D |

### Australian IDs
| Entity Type | Description | Example |
|------------|-------------|---------|
| `AU_ABN` | Australian Business Number | 51 824 753 556 |
| `AU_ACN` | Australian Company Number | 123 456 789 |
| `AU_TFN` | Australian Tax File Number | 123 456 782 |
| `AU_MEDICARE` | Australian Medicare number | 2123 45670 1 |

### Indian IDs
| Entity Type | Description | Example |
|------------|-------------|---------|
| `IN_PAN` | Indian PAN number | ABCDE1234F |
| `IN_AADHAAR` | Aadhaar number | 1234 5678 9012 |
| `IN_VEHICLE_REGISTRATION` | Vehicle registration | MH01AB1234 |

### Contact & Communication
| Entity Type | Description | Example |
|------------|-------------|---------|
| `EMAIL_ADDRESS` | Email addresses | user@example.com |
| `PHONE_NUMBER` | Phone numbers | +1-555-123-4567 |
| `URL` | Web URLs | https://example.com |
| `IP_ADDRESS` | IP addresses | 192.168.1.1 |

### Personal & Location Data
| Entity Type | Description | Example |
|------------|-------------|---------|
| `PERSON` | Person names | John Doe |
| `LOCATION` | Geographic locations | New York |
| `ORGANIZATION` | Organization names | Microsoft Corp |
| `DATE_TIME` | Dates and times | 2024-11-26 |
| `AGE` | Age values | 25 years old |

### Professional
| Entity Type | Description | Example |
|------------|-------------|---------|
| `MEDICAL_LICENSE` | Medical license numbers | A123456 |
| `NRP` | Nationalities, religions, politics | American, Buddhist |

### Generic
| Entity Type | Description | Example |
|------------|-------------|---------|
| `ID` | Generic ID numbers | ID-123456 |

## How to Use

### 1. View Current Configuration

```bash
cat pii_config.csv
```

### 2. Edit Configuration

Open `pii_config.csv` and change `status` values:

```csv
field_name,status
CREDIT_CARD,enabled      # Will detect credit cards
EMAIL_ADDRESS,disabled   # Will NOT detect emails
PHONE_NUMBER,enabled     # Will detect phone numbers
IP_ADDRESS,disabled      # Will NOT detect IPs
```

### 3. Run Detection with Config

**Using Docker:**
```bash
docker-compose run --rm detector
```

**Using Python directly:**
```bash
export CONFIG_FILE=pii_config.csv
python3 src/detector.py
```

### 4. Use Custom Config File

**Docker:**
```yaml
# In docker-compose.yml
environment:
  - CONFIG_FILE=/data/my_custom_config.csv
```

**Python:**
```bash
export CONFIG_FILE=/path/to/custom_config.csv
python3 src/detector.py
```

## Configuration Examples

### Example 1: Only Financial Data
```csv
field_name,status
CREDIT_CARD,enabled
IBAN_CODE,enabled
US_BANK_NUMBER,enabled
CRYPTO,enabled
# All others disabled
EMAIL_ADDRESS,disabled
PHONE_NUMBER,disabled
PERSON,disabled
...
```

### Example 2: Personal Identifiers Only
```csv
field_name,status
US_SSN,enabled
US_DRIVER_LICENSE,enabled
US_PASSPORT,enabled
UK_NHS,enabled
AU_TFN,enabled
IN_AADHAAR,enabled
# All others disabled
CREDIT_CARD,disabled
EMAIL_ADDRESS,disabled
...
```

### Example 3: Contact Information Only
```csv
field_name,status
EMAIL_ADDRESS,enabled
PHONE_NUMBER,enabled
URL,enabled
IP_ADDRESS,enabled
# All others disabled
CREDIT_CARD,disabled
US_SSN,disabled
...
```

### Example 4: Everything Except Technical Data
```csv
field_name,status
# Enable personal/financial
CREDIT_CARD,enabled
EMAIL_ADDRESS,enabled
PERSON,enabled
US_SSN,enabled

# Disable technical data
IP_ADDRESS,disabled
URL,disabled
DATE_TIME,disabled
```

## Comparison: Before and After Config

### Without Config (All Entities)
Detects everything Presidio supports (~30 entity types)

**Example output:**
- 25,097 total detections
- IP_ADDRESS: 10,712
- URL: 6,047
- DATE_TIME: 3,927
- LOCATION: 1,268
- PERSON: 922
- CREDIT_CARD: 286
- And 20+ more types...

### With Config (Filtered)
Only detects enabled entity types

**Example output:**
- 1,029 total detections
- PERSON: 775
- CREDIT_CARD: 244
- US_DRIVER_LICENSE: 10

## Benefits

✅ **Focused Detection**: Only detect what matters to your use case  
✅ **Faster Processing**: Skip unnecessary entity types  
✅ **Reduced False Positives**: Avoid detecting unwanted patterns  
✅ **Compliance**: Match specific regulatory requirements  
✅ **Cost Efficiency**: Less data to process and store  

## Tips

1. **Start Broad**: Begin with all entities enabled, then narrow down
2. **Review Results**: Check what's being detected, adjust as needed
3. **Use Cases**: Different configs for different environments (dev/prod)
4. **Version Control**: Track config changes in git
5. **Test**: Validate config changes with sample data first

## Validation

The detector will:
- ✅ Warn if config file is missing (defaults to all entities)
- ✅ Warn if entity names in config don't match Presidio
- ✅ Show which entities are enabled in the logs
- ✅ Only detect configured entity types

## Environment Variables

```bash
CONFIG_FILE=/data/pii_config.csv    # Path to config file
INPUT_FILE=/data/input.csv          # Input logs
OUTPUT_FILE=/data/output.log        # Detection output
MIN_CONFIDENCE=0.5                  # Confidence threshold
LANGUAGE=en                         # Language code
```

## Troubleshooting

**Q: Config not being used?**
- Check CONFIG_FILE path is correct
- Verify file format (CSV with field_name,status columns)
- Check logs for "Configuration loaded" message

**Q: No detections for enabled entity?**
- Entity might not exist in your log data
- Check MIN_CONFIDENCE threshold isn't too high
- Verify entity name matches Presidio exactly

**Q: Too many/few detections?**
- Adjust MIN_CONFIDENCE (lower = more detections)
- Review which entities are enabled
- Check sample logs to see what PII exists

## Advanced Usage

### Multiple Configs for Different Scenarios

```bash
# Financial audit
docker-compose run --rm -e CONFIG_FILE=/data/config_financial.csv detector

# Privacy compliance check
docker-compose run --rm -e CONFIG_FILE=/data/config_personal.csv detector

# Security scan
docker-compose run --rm -e CONFIG_FILE=/data/config_security.csv detector
```

### Programmatic Config Generation

```python
import pandas as pd

# Create custom config
config = {
    'field_name': ['CREDIT_CARD', 'EMAIL_ADDRESS', 'PERSON'],
    'status': ['enabled', 'enabled', 'enabled']
}
df = pd.DataFrame(config)
df.to_csv('custom_config.csv', index=False)
```

## See Also

- [README.md](README.md) - Main documentation
- [USAGE_EXAMPLES.md](USAGE_EXAMPLES.md) - Usage examples
- [Microsoft Presidio Documentation](https://microsoft.github.io/presidio/)
