"""
Debug script to check input directory structure.
"""

from pathlib import Path
import os

def debug_directory_structure():
    """Print the directory structure to understand the issue."""
    print("🔍 Debugging Directory Structure")
    print("=" * 50)
    
    # Current directory
    current_dir = Path(__file__).parent
    print(f"Current script directory: {current_dir}")
    
    # Parent directory (project root)
    project_root = current_dir.parent
    print(f"Project root: {project_root}")
    
    # Input directory
    input_dir = project_root / "input"
    print(f"Input directory: {input_dir}")
    print(f"Input directory exists: {input_dir.exists()}")
    
    if input_dir.exists():
        print(f"\n📁 Contents of input directory:")
        files = list(input_dir.glob("*.*"))
        if files:
            for file in files:
                print(f"   - {file.name} (size: {file.stat().st_size} bytes)")
        else:
            print("   (empty)")
    
    # Check if we can access the parent directory
    print(f"\n📁 Contents of project root:")
    root_files = list(project_root.glob("*"))
    for item in root_files:
        if item.is_dir():
            print(f"   📁 {item.name}/")
        else:
            print(f"   📄 {item.name}")

if __name__ == "__main__":
    debug_directory_structure()