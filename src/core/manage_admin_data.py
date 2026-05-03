"""
Read XML files using io functions (Public API)
"""
from src.core.io import _read_internal, _write_internal
import xml.etree.ElementTree as ET
from src.core.func.return_core_result import CoreResult


def read_xml(filename: str, path: str):
    """
    Read XML file (Public API)
    
    Args:
        filename: Name of the XML file to read
        path: Directory path where file is located
    
    Returns:
        CoreResult with xml_content and file_path
    """
    try:
        data, file_path = _read_internal(
            filename=filename,
            path=path,
            lock_type="thread",
            storage_type="local"
        )
        return CoreResult(data={
            "content": data,
            "file_path": file_path
        }).to_dict()
    except Exception as e:
        return CoreResult(error=str(e)).to_dict()


def create_paths_xml(filename: str, path: str, paths_list: list):
    """
    Create an XML file with mandatory paths structure (Public API)
    
    Args:
        filename: Name of the XML file to create
        path: Directory path where file will be saved
        paths_list: List of paths to include in XML
    
    Returns:
        CoreResult with file_path
    """
    try:
        # Create root element
        root = ET.Element("mandatory")
        paths_element = ET.SubElement(root, "paths")
        
        # Add each path from the list
        for path_item in paths_list:
            path_element = ET.SubElement(paths_element, "path")
            path_element.text = path_item
        
        # Convert to string
        xml_string = ET.tostring(root, encoding="unicode")
        
        # Write using internal io function
        file_path = _write_internal(
            filename=filename,
            path=path,
            data=xml_string,
            lock_type="thread",
            storage_type="local"
        )
        
        return CoreResult(data={
            "file_path": file_path,
            "paths_count": len(paths_list)
        }).to_dict()
    except Exception as e:
        return CoreResult(error=str(e)).to_dict()

