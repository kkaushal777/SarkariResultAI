# Clean up the orphaned data between route decorator and function definition

with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find and replace the problematic section
# Find the pattern: @app.route('/admin/status')\n<garbage>\ndef admin_status():
import re

pattern = r"(@app\.route\('/admin/status'\)\n).*?(def admin_status\(\):)"
replacement = r"\1\2"

cleaned_content = re.sub(pattern, replacement, content, flags=re.DOTALL)

with open('app.py', 'w', encoding='utf-8') as f:
    f.write(cleaned_content)

print("Cleaned up orphaned content between route decorator and function definition.")
