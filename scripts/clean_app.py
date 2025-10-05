# Quick script to clean up app.py by removing orphaned hardcoded job blocks

with open('app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Delete lines 622-978 (orphaned hardcoded blocks, 0-indexed so 621-977)
cleaned_lines = lines[:621] + lines[978:]

with open('app.py', 'w', encoding='utf-8') as f:
    f.writelines(cleaned_lines)

print(f"Removed {978 - 621} orphaned lines. File cleaned.")
