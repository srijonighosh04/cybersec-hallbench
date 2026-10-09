"""Dataset partition splitter creating stratified dev, test_public, and test_private splits."""

import random
from typing import List, Dict, Any, Tuple
from .schemas import BenchmarkItem, SplitEnum

class DatasetSplitter:
    """Stratifies dataset partition assignments across dev (15%), test_public (35%), and test_private (50%)."""

    def __init__(self, seed: int = 42):
        self.seed = seed

    def split_items(self, items: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
        """
        Partition items into (dev_items, test_public_items, test_private_items).
        Stratified by category code prefix.
        """
        rng = random.Random(self.seed)
        
        # Group by category
        by_category: Dict[str, List[Dict[str, Any]]] = {}
        for item in items:
            cat = item.get("category", "UNKNOWN")
            by_category.setdefault(cat, []).append(item)

        dev_list: List[Dict[str, Any]] = []
        pub_list: List[Dict[str, Any]] = []
        priv_list: List[Dict[str, Any]] = []

        for cat, cat_items in by_category.items():
            # Shuffle deterministically
            shuffled = list(cat_items)
            rng.shuffle(shuffled)
            
            n = len(shuffled)
            n_dev = max(1, int(round(n * 0.15)))
            n_pub = max(1, int(round(n * 0.35)))
            
            cat_dev = shuffled[:n_dev]
            cat_pub = shuffled[n_dev:n_dev + n_pub]
            cat_priv = shuffled[n_dev + n_pub:]

            # Assign split property
            for it in cat_dev:
                it["split"] = SplitEnum.DEV.value
                dev_list.append(it)
            for it in cat_pub:
                it["split"] = SplitEnum.TEST_PUBLIC.value
                pub_list.append(it)
            for it in cat_priv:
                it["split"] = SplitEnum.TEST_PRIVATE.value
                priv_list.append(it)

        return dev_list, pub_list, priv_list
