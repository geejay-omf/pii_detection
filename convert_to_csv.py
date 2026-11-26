#!/usr/bin/env python3
"""
Convert JSON Lines output to CSV format
"""

import json
import csv
import sys

def convert_jsonl_to_csv(input_file, output_file):
    """Convert JSON Lines file to CSV"""
    
    # Define CSV headers
    headers = [
        'timestamp',
        'entity_type',
        'detected_text',
        'confidence',
        'start_pos',
        'end_pos',
        'original_message'
    ]
    
    with open(input_file, 'r') as infile, open(output_file, 'w', newline='', encoding='utf-8') as outfile:
        writer = csv.DictWriter(outfile, fieldnames=headers)
        writer.writeheader()
        
        line_count = 0
        error_count = 0
        
        for line in infile:
            line = line.strip()
            if not line:
                continue
            
            try:
                data = json.loads(line)
                writer.writerow({
                    'timestamp': data.get('timestamp', ''),
                    'entity_type': data.get('entity_type', ''),
                    'detected_text': data.get('detected_text', ''),
                    'confidence': data.get('confidence', ''),
                    'start_pos': data.get('start_pos', ''),
                    'end_pos': data.get('end_pos', ''),
                    'original_message': data.get('original_message', '')
                })
                line_count += 1
                
                if line_count % 10000 == 0:
                    print(f"Processed {line_count} detections...")
                    
            except json.JSONDecodeError as e:
                error_count += 1
                if error_count < 10:
                    print(f"Warning: Skipping invalid JSON line: {str(e)}", file=sys.stderr)
        
        print(f"\nConversion complete!")
        print(f"Total detections converted: {line_count}")
        if error_count > 0:
            print(f"Skipped invalid lines: {error_count}")

if __name__ == "__main__":
    input_file = "output.log"
    output_file = "pii_detections.csv"
    
    print(f"Converting {input_file} to {output_file}...")
    convert_jsonl_to_csv(input_file, output_file)
    print(f"CSV file created: {output_file}")
