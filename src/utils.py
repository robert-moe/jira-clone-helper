import os
import csv
import json
import hashlib

from typing import Dict, Any

def adjust_column_width(sheet):
     # Iterate over all columns and adjust their widths
    for column in sheet.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(cell.value)
            except:
                pass
        adjusted_width = (max_length + 2)
        sheet.column_dimensions[column_letter].width = adjusted_width

def read_csv_with_header(filename):
    """Reads a CSV file with a header and returns the data as a list of dictionaries."""
    data = []
    with open(filename, 'r', newline='') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            data.append(row)
    return data

def file_to_dict(filename):
    """Reads a JSON file returns the data as a dictionary."""
    with open(filename, 'r') as file:
        map_file = json.load(file)
    return map_file

def create_file_directory(filename):
    """Create directories if doesn't exist"""
    directory = os.path.dirname(filename)
    if not os.path.exists(directory):
        os.makedirs(directory)

def dict_to_csv(data, filename):
    create_file_directory(filename)
    """Writes a dictionary to a CSV file."""
    with open(filename, 'w', newline='') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)

def dict_to_file(data, filename):
    """Create directories if doesn't exist"""
    directory = os.path.dirname(filename)
    if not os.path.exists(directory):
        os.makedirs(directory)

    """Writes a JSON object to file."""    
    with open(filename, 'w') as file:
        json.dump(data, file, indent=4)

def dict_hash(dictionary: Dict[str, Any]) -> str:
    dhash = hashlib.md5()
    encoded = json.dumps(dictionary, sort_keys=True).encode()
    dhash.update(encoded)
    return dhash.hexdigest()


