"""Seed setting utility for experiment reproducibility."""

import random
import os

def set_seed(seed: int = 42) -> None:
    """Set explicit random seeds for Python stdlib random and environment variables."""
    random.seed(seed)
    os.environ["PYTHONHASHSEED"] = str(seed)
    
    # Try setting numpy seed if numpy is installed
    try:
        import numpy as np
        np.random.seed(seed)
    except ImportError:
        pass
        
    # Try setting torch seed if torch is installed
    try:
        import torch
        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)
    except ImportError:
        pass
