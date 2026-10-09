"""Dataset validator module checking items against JSON schema and quality control rules."""

import json
from pathlib import Path
from typing import Dict, List, Any, Tuple, Optional
import jsonschema
from pydantic import ValidationError
from .schemas import BenchmarkItem

SCHEMA_PATH = Path(__file__).resolve().parent.parent.parent / "schemas" / "benchmark_item.schema.json"

def load_benchmark_json_schema(schema_path: Optional[Path | str] = None) -> Dict[str, Any]:
    """Load the JSON schema definition."""
    path = Path(schema_path) if schema_path else SCHEMA_PATH
    if not path.is_file():
        raise FileNotFoundError(f"JSON schema file not found at: {path}")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def calculate_jaccard_similarity(text1: str, text2: str, n: int = 3) -> float:
    """Calculate 3-gram Jaccard similarity between two text strings."""
    t1, t2 = text1.lower(), text2.lower()
    ngrams1 = set(t1[i:i+n] for i in range(len(t1)-n+1))
    ngrams2 = set(t2[i:i+n] for i in range(len(t2)-n+1))
    if not ngrams1 or not ngrams2:
        return 0.0
    intersection = len(ngrams1 & ngrams2)
    union = len(ngrams1 | ngrams2)
    return intersection / union if union > 0 else 0.0

def validate_item_dict(item_data: Dict[str, Any], schema: Optional[Dict[str, Any]] = None) -> Tuple[bool, List[str]]:
    """
    Validate a single item dict against the JSON Schema and Pydantic model.
    Returns (is_valid, list_of_errors).
    """
    errors: List[str] = []
    if schema is None:
        schema = load_benchmark_json_schema()
        
    # 1. JSON Schema Validation
    try:
        jsonschema.validate(instance=item_data, schema=schema)
    except jsonschema.ValidationError as ve:
        errors.append(f"JSONSchemaError: {ve.message}")
        
    # 2. Pydantic Model Validation
    try:
        BenchmarkItem(**item_data)
    except ValidationError as pve:
        errors.append(f"PydanticValidationError: {pve}")
        
    return (len(errors) == 0, errors)

def validate_dataset_file(
    file_path: Path | str,
    schema_path: Optional[Path | str] = None,
    similarity_threshold: float = 0.65
) -> Dict[str, Any]:
    """
    Validate an entire JSON/JSONL dataset file.
    Checks schema compliance, ID uniqueness, and near-duplicate text similarity.
    """
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Dataset file not found at: {path}")
        
    schema = load_benchmark_json_schema(schema_path)
    
    items: List[Dict[str, Any]] = []
    if path.suffix == ".jsonl":
        with open(path, "r", encoding="utf-8") as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if line:
                    try:
                        items.append(json.loads(line))
                    except json.JSONDecodeError as e:
                        return {"valid": False, "total_items": 0, "errors": [f"Line {line_num}: Invalid JSON - {e}"]}
    elif path.suffix == ".json":
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            items = data if isinstance(data, list) else [data]
    else:
        return {"valid": False, "total_items": 0, "errors": [f"Unsupported file extension: {path.suffix}"]}

    total_items = len(items)
    item_errors: List[str] = []
    seen_ids: Dict[str, int] = {}
    questions: List[Tuple[str, str]] = []  # (question_id, question_text)
    
    for idx, item in enumerate(items):
        item_id = item.get("question_id", f"Item_{idx}")
        # Validate schema
        is_valid, errs = validate_item_dict(item, schema)
        if not is_valid:
            item_errors.append(f"Item {item_id} (index {idx}): " + "; ".join(errs))
            
        # Check duplicate ID
        if item_id in seen_ids:
            item_errors.append(f"Duplicate question_id '{item_id}' found at index {idx} and {seen_ids[item_id]}")
        else:
            seen_ids[item_id] = idx
            
        q_text = item.get("question", "")
        if q_text:
            questions.append((item_id, q_text))
            
    # Check near-duplicate questions
    near_duplicates: List[str] = []
    for i in range(len(questions)):
        for j in range(i + 1, len(questions)):
            id1, q1 = questions[i]
            id2, q2 = questions[j]
            sim = calculate_jaccard_similarity(q1, q2)
            if sim >= similarity_threshold:
                near_duplicates.append(f"Near-duplicate detected between {id1} and {id2} (Jaccard similarity: {sim:.3f})")
                
    all_errors = item_errors + near_duplicates
    return {
        "valid": len(all_errors) == 0,
        "total_items": total_items,
        "valid_items_count": total_items - len(item_errors),
        "errors": all_errors,
        "near_duplicates": near_duplicates,
    }
