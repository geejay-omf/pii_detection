# Quick Config Reference

## 🚀 Quick Start

### 1. View Current Config
```bash
cat pii_config.csv
```

### 2. Edit Config
Open `pii_config.csv` and change `enabled`/`disabled`:

```csv
field_name,status
CREDIT_CARD,enabled      ✅ Will detect
EMAIL_ADDRESS,disabled   ❌ Will skip
PHONE_NUMBER,enabled     ✅ Will detect
IP_ADDRESS,disabled      ❌ Will skip
```

### 3. Run Detection
```bash
docker-compose run --rm detector
```

## 📋 All Supported Fields

```csv
field_name,status
CREDIT_CARD,enabled
EMAIL_ADDRESS,enabled
PHONE_NUMBER,enabled
US_SSN,enabled
PERSON,enabled
LOCATION,enabled
DATE_TIME,enabled
IP_ADDRESS,enabled
URL,enabled
IBAN_CODE,enabled
US_BANK_NUMBER,enabled
US_DRIVER_LICENSE,enabled
US_PASSPORT,enabled
US_ITIN,enabled
UK_NHS,enabled
AU_ABN,enabled
AU_ACN,enabled
AU_TFN,enabled
AU_MEDICARE,enabled
IN_PAN,enabled
IN_AADHAAR,enabled
IN_VEHICLE_REGISTRATION,enabled
SG_NRIC_FIN,enabled
CRYPTO,enabled
MEDICAL_LICENSE,enabled
NRP,enabled
ORGANIZATION,enabled
AGE,enabled
ID,enabled
```

## 🎯 Common Scenarios

### Financial Data Only
```csv
CREDIT_CARD,enabled
IBAN_CODE,enabled
US_BANK_NUMBER,enabled
CRYPTO,enabled
# Set all others to disabled
```

### Personal IDs Only
```csv
US_SSN,enabled
US_DRIVER_LICENSE,enabled
US_PASSPORT,enabled
UK_NHS,enabled
AU_TFN,enabled
IN_AADHAAR,enabled
# Set all others to disabled
```

### Contact Info Only
```csv
EMAIL_ADDRESS,enabled
PHONE_NUMBER,enabled
URL,enabled
IP_ADDRESS,enabled
# Set all others to disabled
```

### High-Risk PII Only
```csv
CREDIT_CARD,enabled
US_SSN,enabled
US_PASSPORT,enabled
# Set all others to disabled
```

## ⚡ Tips

1. **Change Config**: Edit `pii_config.csv`, save, then run again
2. **Status Values**: Use exactly `enabled` or `disabled` (lowercase)
3. **Field Names**: Must match Presidio names exactly (case-sensitive)
4. **Quick Test**: Enable only 1-2 fields to test quickly
5. **Performance**: Fewer enabled fields = faster processing

## 📊 Impact Example

**All Enabled (29 fields)**
- Detections: 25,097
- Types: 15
- Time: ~83 seconds

**Only 8 Enabled**
- Detections: 1,029
- Types: 3
- Time: ~40 seconds

**96% reduction in detections!**

## 🔧 Troubleshooting

**No detections?**
- Check field names are correct
- Verify status is `enabled`
- Check MIN_CONFIDENCE isn't too high

**Wrong entities detected?**
- Review `pii_config.csv`
- Look for typos in field names
- Check Docker logs for warnings

**Config ignored?**
- Verify file exists: `ls pii_config.csv`
- Check Docker logs for "Configuration loaded"
- Ensure file has correct format

## 📖 Full Documentation

See [CONFIG_GUIDE.md](CONFIG_GUIDE.md) for complete details.
