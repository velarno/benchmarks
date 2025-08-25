#!/usr/bin/env python3
"""
Synthetic Data Generator for JSON Constraint Files

This script reads JSON files from the ./data/ directory and creates additional synthetic 
records by shuffling string values or incrementing numeric values (stored as strings).

Features:
- Automatically detects numeric values in string format
- Shuffles non-numeric string values within each field
- Increments numeric values (years, months, days, version numbers)
- Preserves original data structure
- Generates configurable number of synthetic records
"""

import json
import random
import re
import argparse
import os
from pathlib import Path
from typing import List, Dict, Any
from copy import deepcopy


class SyntheticDataGenerator:
    def __init__(self, data_dir: str = "./data", seed: int = None):
        """
        Initialize the synthetic data generator.
        
        Args:
            data_dir: Directory containing JSON files
            seed: Random seed for reproducible results
        """
        self.data_dir = Path(data_dir)
        if seed is not None:
            random.seed(seed)
    
    def is_numeric_string(self, value: str) -> bool:
        """
        Check if a string represents a numeric value.
        
        Args:
            value: String to check
            
        Returns:
            True if the string represents a number
        """
        # Check for integers (including years, months, days)
        if value.isdigit():
            return True
        
        # Check for version strings like "v1", "v2", "v3"
        if re.match(r'^v\d+$', value):
            return True
        
        # Check for decimal numbers
        try:
            float(value)
            return True
        except ValueError:
            return False
    
    def increment_numeric_string(self, value: str, increment: int = 1) -> str:
        """
        Increment a numeric string value.
        
        Args:
            value: String containing numeric value
            increment: Amount to increment by
            
        Returns:
            Incremented value as string
        """
        # Handle version strings like "v1", "v2"
        if re.match(r'^v\d+$', value):
            version_num = int(value[1:]) + increment
            return f"v{version_num}"
        
        # Handle regular integers
        if value.isdigit():
            return str(int(value) + increment)
        
        # Handle decimal numbers
        try:
            return str(float(value) + increment)
        except ValueError:
            return value
    
    def generate_synthetic_values(self, original_values: List[str], 
                                 num_variations: int = 50) -> List[str]:
        """
        Generate synthetic variations of a list of values.
        
        Args:
            original_values: List of original string values
            num_variations: Number of synthetic variations to generate
            
        Returns:
            List containing original values plus synthetic variations
        """
        synthetic_values = original_values.copy()
        
        # Separate numeric and non-numeric values
        numeric_values = [v for v in original_values if self.is_numeric_string(v)]
        string_values = [v for v in original_values if not self.is_numeric_string(v)]
        
        for _ in range(num_variations):
            # For numeric values, increment them
            if numeric_values:
                base_value = random.choice(numeric_values)
                increment = random.randint(1, 5)
                new_value = self.increment_numeric_string(base_value, increment)
                if new_value not in synthetic_values:
                    synthetic_values.append(new_value)
            
            # For string values, create variations by shuffling or combining
            if string_values and len(string_values) > 1:
                # Create compound names by combining parts
                value1 = random.choice(string_values)
                value2 = random.choice(string_values)
                
                if value1 != value2:
                    # Try different combination strategies
                    strategies = [
                        f"{value1}_{value2}",
                        f"{value1}-{value2}",
                        f"new_{value1}",
                        f"{value1}_v2",
                        f"modified_{value1}"
                    ]
                    
                    new_value = random.choice(strategies)
                    if new_value not in synthetic_values:
                        synthetic_values.append(new_value)
        
        return synthetic_values
    
    def generate_synthetic_record(self, original_record: Dict[str, List[str]], 
                                 modification_probability: float = 0.7) -> Dict[str, List[str]]:
        """
        Generate a synthetic record by modifying an original record.
        
        Args:
            original_record: Original record to base synthetic record on
            modification_probability: Probability of modifying each field
            
        Returns:
            New synthetic record
        """
        synthetic_record = deepcopy(original_record)
        
        for field_name, field_values in synthetic_record.items():
            if random.random() < modification_probability:
                # Generate synthetic values for this field
                new_values = self.generate_synthetic_values(field_values, 
                                                          num_variations=random.randint(1, 3))
                
                # Randomly sample from the expanded set of values
                sample_size = min(len(new_values), len(field_values) + random.randint(0, 2))
                synthetic_record[field_name] = random.sample(new_values, sample_size)
        
        return synthetic_record
    
    def process_json_file(self, file_path: Path, num_synthetic_records: int = 100) -> Dict[str, Any]:
        """
        Process a single JSON file and generate synthetic records.
        
        Args:
            file_path: Path to the JSON file
            num_synthetic_records: Number of synthetic records to generate
            
        Returns:
            Dictionary containing original and synthetic data
        """
        print(f"Processing {file_path.name}...")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                original_data = json.load(f)
            
            if not isinstance(original_data, list):
                print(f"Warning: {file_path.name} does not contain a list of records")
                return {"original": original_data, "synthetic": []}
            
            synthetic_records = []
            
            for _ in range(num_synthetic_records):
                # Choose a random original record as base
                base_record = random.choice(original_data)
                synthetic_record = self.generate_synthetic_record(base_record)
                synthetic_records.append(synthetic_record)
            
            return {
                "original": original_data,
                "synthetic": synthetic_records,
                "stats": {
                    "original_count": len(original_data),
                    "synthetic_count": len(synthetic_records),
                    "total_count": len(original_data) + len(synthetic_records)
                }
            }
        
        except Exception as e:
            print(f"Error processing {file_path.name}: {e}")
            return {"original": [], "synthetic": [], "stats": {"error": str(e)}}
    
    def generate_all_synthetic_data(self, num_synthetic_records: int = 5, 
                                  output_dir: str = "./synthetic_data") -> None:
        """
        Process all JSON files in the data directory and generate synthetic data.
        
        Args:
            num_synthetic_records: Number of synthetic records per file
            output_dir: Directory to save synthetic data
        """
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        json_files = list(self.data_dir.glob("*.json"))
        
        if not json_files:
            print(f"No JSON files found in {self.data_dir}")
            return
        
        print(f"Found {len(json_files)} JSON files to process")
        
        for json_file in json_files:
            result = self.process_json_file(json_file, num_synthetic_records)
            
            # Save synthetic data only
            synthetic_file = output_path / f"synthetic-{json_file.name}"
            with open(synthetic_file, 'w', encoding='utf-8') as f:
                json.dump(result["synthetic"], f, indent=2, ensure_ascii=False)
            
            # Print statistics
            stats = result["stats"]
            if "error" not in stats:
                print(f"  ✓ {json_file.name}: {stats['original_count']} original + "
                      f"{stats['synthetic_count']} synthetic = {stats['total_count']} total records")
            else:
                print(f"  ✗ {json_file.name}: {stats['error']}")
        
        print(f"\nSynthetic data saved to {output_path}/")

def main():
    """Main function to run the synthetic data generator."""
    parser = argparse.ArgumentParser(description="Generate synthetic data from JSON constraint files")
    parser.add_argument("--data-dir", default="./data", 
                       help="Directory containing JSON files (default: ./data)")
    parser.add_argument("--output-dir", default="./synthetic_data",
                       help="Directory to save synthetic data (default: ./synthetic_data)")
    parser.add_argument("--num-records", type=int, default=100,
                       help="Number of synthetic records to generate per file (default: 100)")
    parser.add_argument("--seed", type=int, default=None,
                       help="Random seed for reproducible results")
    
    args = parser.parse_args()
    
    # Check if data directory exists
    if not os.path.exists(args.data_dir):
        print(f"Error: Data directory '{args.data_dir}' does not exist")
        return
    
    # Initialize generator
    generator = SyntheticDataGenerator(data_dir=args.data_dir, seed=args.seed)
    
    # Generate synthetic data
    generator.generate_all_synthetic_data(
        num_synthetic_records=args.num_records,
        output_dir=args.output_dir
    )


if __name__ == "__main__":
    main()
