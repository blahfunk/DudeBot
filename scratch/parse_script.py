import json
import re
import os

script_path = os.path.join(os.path.dirname(__file__), '..', 'new_script.txt')
out_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'script_parsed.json')

with open(script_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

parsed = []
current_character = None
current_text = []

for line in lines:
    original_line = line.rstrip('\n')
    stripped = original_line.strip()
    if not stripped:
        continue
    
    indent = len(original_line) - len(original_line.lstrip())
    
    # Character name is deeply indented, uppercase
    if indent >= 25 and stripped.upper() == stripped and any(c.isalpha() for c in stripped):
        if current_character and current_text:
            parsed.append({
                "character": current_character,
                "text": " ".join(current_text)
            })
        current_character = stripped.split('(')[0].strip()
        current_text = []
    
    # Dialogue is indented ~10 to 24 spaces
    elif current_character is not None and 10 <= indent < 25:
        if stripped.startswith('(') and stripped.endswith(')'):
            continue
        current_text.append(stripped)
    
    # If it's a scene heading or action (indent < 10)
    elif indent < 10:
        if current_character and current_text:
            parsed.append({
                "character": current_character,
                "text": " ".join(current_text)
            })
        current_character = None
        current_text = []

if current_character and current_text:
    parsed.append({
        "character": current_character,
        "text": " ".join(current_text)
    })

# Clean up any extra spaces
for p in parsed:
    p['text'] = re.sub(r'\s+', ' ', p['text']).strip()

with open(out_path, 'w', encoding='utf-8') as f:
    json.dump(parsed, f, indent=2)

print(f"Parsed {len(parsed)} dialogue lines.")
