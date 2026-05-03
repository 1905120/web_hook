"""
Data input handler - actual read logic
"""
import os
import json
import xml.etree.ElementTree as ET
from pathlib import Path


def read_local_json(filename: str, path: str) -> tuple:
    """Read JSON file from local storage"""
    file_path = os.path.join(path, filename)
    
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    with open(file_path, 'r') as f:
        data = json.load(f)
    
    return data, file_path


def read_local_xml(filename: str, path: str) -> tuple:
    """Read and parse XML file from local storage"""
    file_path = os.path.join(path, filename)
    
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    try:
        tree = ET.parse(file_path)
        root = tree.getroot()
        # Convert XML to dictionary for easier handling
        data = _xml_to_dict(root)
    except ET.ParseError as e:
        raise ValueError(f"Invalid XML file {file_path}: {str(e)}")
    
    return data, file_path


def read_local_text(filename: str, path: str) -> tuple:
    """Read text file from local storage"""
    file_path = os.path.join(path, filename)
    
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    with open(file_path, 'r') as f:
        data = f.read()
    
    return data, file_path


def _xml_to_dict(element) -> dict:
    """Convert XML element to dictionary"""
    result = {element.tag: {} if element.attrib else None}
    children = list(element)
    
    if children:
        dd = {}
        for dc in map(_xml_to_dict, children):
            for k, v in dc.items():
                if k in dd:
                    if not isinstance(dd[k], list):
                        dd[k] = [dd[k]]
                    dd[k].append(v)
                else:
                    dd[k] = v
        result = {element.tag: dd}
    elif element.text:
        result[element.tag] = element.text.strip()
    
    return result


def read_local(filename: str, path: str) -> tuple:
    """Read file from local storage - auto-detect format by extension"""
    extension = os.path.splitext(filename)[1].lower()
    
    if extension == ".json":
        return read_local_json(filename, path)
    elif extension == ".xml":
        return read_local_xml(filename, path)
    else:
        return read_local_text(filename, path)
