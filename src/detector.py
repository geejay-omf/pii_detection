#!/usr/bin/env python3
"""
PII Detection Service using Microsoft Presidio
Detects PII and credit card information in CloudWatch logs from CSV files
"""

import os
import sys
import json
import time
import logging
from typing import List, Dict, Any
from datetime import datetime

import pandas as pd
from presidio_analyzer import AnalyzerEngine, RecognizerRegistry
from presidio_analyzer.nlp_engine import NlpEngineProvider

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PIIDetector:
    """PII Detection service using Microsoft Presidio"""
    
    def __init__(self, min_confidence: float = 0.5, language: str = "en", config_file: str = None):
        """
        Initialize the PII detector
        
        Args:
            min_confidence: Minimum confidence score for detections (0.0 to 1.0)
            language: Language code for NLP model
            config_file: Path to CSV config file for enabling/disabling entity types
        """
        self.min_confidence = min_confidence
        self.language = language
        self.analyzer = None
        self.enabled_entities = None
        self.stats = {
            'total_logs': 0,
            'logs_with_pii': 0,
            'total_detections': 0,
            'detections_by_type': {}
        }
        
        logger.info(f"Initializing PII Detector (min_confidence={min_confidence}, language={language})")
        
        # Load entity configuration if provided
        if config_file and os.path.exists(config_file):
            self.enabled_entities = self._load_config(config_file)
            logger.info(f"Loaded configuration from {config_file}")
            logger.info(f"Enabled entities: {', '.join(self.enabled_entities)}")
        else:
            logger.info("No config file provided - will detect all entity types")
        
        self._initialize_analyzer()
    
    def _load_config(self, config_file: str) -> List[str]:
        """
        Load entity configuration from CSV file
        
        Args:
            config_file: Path to CSV config file
            
        Returns:
            List of enabled entity types
        """
        enabled_entities = []
        disabled_entities = []
        
        try:
            df = pd.read_csv(config_file)
            
            # Validate columns
            if 'field_name' not in df.columns or 'status' not in df.columns:
                logger.error("Config file must contain 'field_name' and 'status' columns")
                raise ValueError("Invalid config file format")
            
            for _, row in df.iterrows():
                field_name = str(row['field_name']).strip()
                status = str(row['status']).strip().lower()
                
                if status == 'enabled':
                    enabled_entities.append(field_name)
                elif status == 'disabled':
                    disabled_entities.append(field_name)
            
            logger.info(f"Configuration loaded: {len(enabled_entities)} enabled, {len(disabled_entities)} disabled")
            
        except Exception as e:
            logger.error(f"Error loading config file: {e}")
            raise
        
        return enabled_entities
    
    def _initialize_analyzer(self):
        """Initialize Presidio Analyzer with NLP model"""
        try:
            # Create NLP engine configuration
            configuration = {
                "nlp_engine_name": "spacy",
                "models": [{"lang_code": self.language, "model_name": "en_core_web_lg"}]
            }
            
            # Create NLP engine provider
            provider = NlpEngineProvider(nlp_configuration=configuration)
            nlp_engine = provider.create_engine()
            
            # Initialize analyzer with all recognizers
            self.analyzer = AnalyzerEngine(
                nlp_engine=nlp_engine,
                supported_languages=[self.language]
            )
            
            # Get list of supported entities
            supported_entities = self.analyzer.get_supported_entities(language=self.language)
            logger.info(f"Analyzer initialized successfully")
            logger.info(f"All supported entity types: {', '.join(supported_entities)}")
            
            # Log which entities will be detected
            if self.enabled_entities:
                # Find entities that are in config but not supported
                unsupported = set(self.enabled_entities) - set(supported_entities)
                if unsupported:
                    logger.warning(f"Entities in config but not supported by analyzer: {', '.join(unsupported)}")
                
                # Find enabled entities that are supported
                valid_enabled = set(self.enabled_entities) & set(supported_entities)
                logger.info(f"Will detect these entity types: {', '.join(sorted(valid_enabled))}")
            
        except Exception as e:
            logger.error(f"Failed to initialize analyzer: {e}")
            raise
    
    def detect_pii(self, text: str) -> List[Dict[str, Any]]:
        """
        Detect PII in a text string
        
        Args:
            text: Input text to analyze
            
        Returns:
            List of detected PII entities with metadata
        """
        if not text or not isinstance(text, str):
            return []
        
        try:
            # Analyze text with Presidio, optionally filtering by enabled entities
            results = self.analyzer.analyze(
                text=text,
                language=self.language,
                score_threshold=self.min_confidence,
                entities=self.enabled_entities  # None means all entities, otherwise filtered list
            )
            
            # Convert results to dict format
            detections = []
            for result in results:
                detection = {
                    'entity_type': result.entity_type,
                    'detected_text': text[result.start:result.end],
                    'confidence': round(result.score, 4),
                    'start_pos': result.start,
                    'end_pos': result.end
                }
                detections.append(detection)
                
                # Update stats
                self.stats['total_detections'] += 1
                entity_type = result.entity_type
                self.stats['detections_by_type'][entity_type] = \
                    self.stats['detections_by_type'].get(entity_type, 0) + 1
            
            return detections
            
        except Exception as e:
            logger.error(f"Error detecting PII in text: {e}")
            return []
    
    def process_csv(self, input_file: str, output_file: str):
        """
        Process CloudWatch logs from CSV file and write detections to output
        
        Args:
            input_file: Path to input CSV file with @timestamp and @message columns
            output_file: Path to output CSV file with detection results
        """
        logger.info(f"Starting processing: {input_file} -> {output_file}")
        start_time = time.time()
        
        # Validate input file
        if not os.path.exists(input_file):
            logger.error(f"Input file not found: {input_file}")
            raise FileNotFoundError(f"Input file not found: {input_file}")
        
        try:
            # Read CSV file
            logger.info("Reading CSV file...")
            df = pd.read_csv(input_file)
            
            # Validate columns
            if '@timestamp' not in df.columns or '@message' not in df.columns:
                logger.error("CSV must contain '@timestamp' and '@message' columns")
                raise ValueError("CSV must contain '@timestamp' and '@message' columns")
            
            self.stats['total_logs'] = len(df)
            logger.info(f"Found {len(df)} log entries")
            
            # Prepare output CSV writer
            import csv
            output_data = []
            
            # Process logs and collect detections
            for idx, row in df.iterrows():
                timestamp = row['@timestamp']
                message = row['@message']
                
                # Skip empty messages
                if pd.isna(message) or not str(message).strip():
                    continue
                
                # Detect PII in message
                detections = self.detect_pii(str(message))
                
                # Collect each detection
                if detections:
                    self.stats['logs_with_pii'] += 1
                    for detection in detections:
                        output_data.append({
                            'timestamp': timestamp,
                            'entity_type': detection['entity_type'],
                            'detected_text': detection['detected_text'],
                            'confidence': detection['confidence'],
                            'start_pos': detection['start_pos'],
                            'end_pos': detection['end_pos'],
                            'original_message': str(message)
                        })
                
                # Progress logging every 100 logs
                if (idx + 1) % 100 == 0:
                    logger.info(f"Processed {idx + 1}/{len(df)} logs...")
            
            # Write all detections to CSV
            if output_data:
                output_df = pd.DataFrame(output_data)
                output_df.to_csv(output_file, index=False)
                logger.info(f"Wrote {len(output_data)} detections to CSV")
            else:
                # Create empty CSV with headers
                pd.DataFrame(columns=['timestamp', 'entity_type', 'detected_text', 'confidence', 
                                     'start_pos', 'end_pos', 'original_message']).to_csv(output_file, index=False)
                logger.info("No detections found, created empty CSV with headers")
            
            # Calculate processing time
            elapsed_time = time.time() - start_time
            
            # Print summary statistics
            self._print_summary(elapsed_time, output_file)
            
        except Exception as e:
            logger.error(f"Error processing CSV: {e}")
            raise
    
    def _print_summary(self, elapsed_time: float, output_file: str):
        """Print processing summary statistics"""
        logger.info("=" * 60)
        logger.info("PROCESSING COMPLETE")
        logger.info("=" * 60)
        logger.info(f"Total logs processed: {self.stats['total_logs']}")
        logger.info(f"Logs with PII detected: {self.stats['logs_with_pii']}")
        logger.info(f"Total PII detections: {self.stats['total_detections']}")
        logger.info(f"Processing time: {elapsed_time:.2f} seconds")
        
        if self.stats['total_logs'] > 0:
            rate = self.stats['total_logs'] / elapsed_time
            logger.info(f"Processing rate: {rate:.2f} logs/second")
        
        if self.stats['detections_by_type']:
            logger.info("\nDetections by type:")
            for entity_type, count in sorted(
                self.stats['detections_by_type'].items(),
                key=lambda x: x[1],
                reverse=True
            ):
                logger.info(f"  {entity_type}: {count}")
        
        logger.info(f"\nResults written to: {output_file}")
        logger.info("=" * 60)


def main():
    """Main entry point for PII detection service"""
    
    # Get configuration from environment variables
    input_file = os.getenv('INPUT_FILE', 'input.csv')
    output_file = os.getenv('OUTPUT_FILE', 'pii_detections.csv')
    min_confidence = float(os.getenv('MIN_CONFIDENCE', '0.9'))
    language = os.getenv('LANGUAGE', 'en')
    config_file = os.getenv('CONFIG_FILE', 'pii_config.csv')
    
    logger.info("PII Detection Service - Starting")
    logger.info(f"Configuration:")
    logger.info(f"  Input file: {input_file}")
    logger.info(f"  Output file: {output_file}")
    logger.info(f"  Minimum confidence: {min_confidence}")
    logger.info(f"  Language: {language}")
    logger.info(f"  Config file: {config_file}")
    
    try:
        # Initialize detector
        detector = PIIDetector(
            min_confidence=min_confidence, 
            language=language,
            config_file=config_file
        )
        
        # Process CSV file
        detector.process_csv(input_file, output_file)
        
        logger.info("PII Detection Service - Completed successfully")
        sys.exit(0)
        
    except FileNotFoundError as e:
        logger.error(f"File error: {e}")
        logger.error("Please ensure input.csv exists in the project root directory")
        sys.exit(1)
        
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        sys.exit(1)
        
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        import traceback
        logger.error(traceback.format_exc())
        sys.exit(1)


if __name__ == "__main__":
    main()
