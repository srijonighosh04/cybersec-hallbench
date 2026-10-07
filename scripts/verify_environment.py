#!/usr/bin/env python3
"""
CyberSec-HallBench Environment Verification Script.

Checks that required packages, configurations, and directory paths exist and are valid.
"""

import sys
import os
from pathlib import Path

def verify_environment() -> bool:
    print("=== CyberSec-HallBench Environment Verification ===")
    print(f"Python Version: {sys.version.split()[0]}")
    
    root_dir = Path(__file__).resolve().parent.parent
    print(f"Project Root: {root_dir}")
    
    required_dirs = [
        "configs",
        "data/raw",
        "data/interim",
        "data/processed",
        "src/data",
        "src/evaluation",
        "src/models",
        "src/experiments",
        "src/analysis",
        "src/utils",
        "tests",
        "notebooks",
        "experiments",
        "results",
        "figures",
        "reports/literature",
        "scripts",
        "docs",
    ]
    
    missing_dirs = []
    for rel_dir in required_dirs:
        dpath = root_dir / rel_dir
        if not dpath.is_dir():
            missing_dirs.append(rel_dir)
            
    if missing_dirs:
        print(f"[FAIL] Missing required directories: {missing_dirs}")
        return False
    else:
        print("[OK] All required directory structures present.")
        
    config_file = root_dir / "configs" / "default_config.yaml"
    if not config_file.is_file():
        print(f"[FAIL] Missing default configuration file: {config_file}")
        return False
    else:
        print("[OK] Default configuration file found.")
        
    print("=== Environment Verification Passed Successfully ===")
    return True

if __name__ == "__main__":
    success = verify_environment()
    sys.exit(0 if success else 1)
