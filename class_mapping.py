import json
import os

with open("class_mapping.json", "r", encoding="utf-8") as f:
    data = json.load(f)

CLASS_MAPPING = {str(k): v for k, v in data.items()}