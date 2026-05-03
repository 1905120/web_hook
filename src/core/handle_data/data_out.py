"""
Data output handler - actual write logic
"""
import os
import json
import xml.etree.ElementTree as ET
from pathlib import Path


def write_local_json(filename: str, path: str, data: dict) -> str:
    """Write JSON file to local storage"""
    Path(path).mkdir(parents=True, exist_ok=True)
    
    file_path = os.path.join(path, filename)
    
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=2)
    
    return file_path


def write_local_xml(filename: str, path: str, data) -> str:
    """Write XML file to local storage with proper formatting"""
    Path(path).mkdir(parents=True, exist_ok=True)
    
    file_path = os.path.join(path, filename)
    
    # If data is a string, write as-is
    if isinstance(data, str):
        with open(file_path, 'w') as f:
            f.write(data)
    else:
        # If data is dict, convert to XML
        root = ET.Element("root")
        _dict_to_xml(data, root)
        tree = ET.ElementTree(root)
        tree.write(file_path, encoding="utf-8", xml_declaration=True)
    
    return file_path


def write_local_text(filename: str, path: str, data: str) -> str:
    """Write text file to local storage"""
    Path(path).mkdir(parents=True, exist_ok=True)
    
    file_path = os.path.join(path, filename)
    
    with open(file_path, 'w') as f:
        f.write(str(data))
    
    return file_path


def _dict_to_xml(data: dict, parent) -> None:
    """Convert dictionary to XML elements"""
    for key, value in data.items():
        if isinstance(value, dict):
            child = ET.SubElement(parent, key)
            _dict_to_xml(value, child)
        elif isinstance(value, list):
            for item in value:
                child = ET.SubElement(parent, key)
                if isinstance(item, dict):
                    _dict_to_xml(item, child)
                else:
                    child.text = str(item)
        else:
            child = ET.SubElement(parent, key)
            child.text = str(value)


def write_local(filename: str, path: str, data) -> str:
    """Write file to local storage - auto-detect format by extension"""
    extension = os.path.splitext(filename)[1].lower()
    
    if extension == ".json":
        return write_local_json(filename, path, data)
    elif extension == ".xml":
        return write_local_xml(filename, path, data)
    else:
        return write_local_text(filename, path, data)
