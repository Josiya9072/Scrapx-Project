import os
import re

def fix_django_tags(content):
    # Regex to find Django tags {% ... %}
    # We want to find cases like {{ a==b }} or {% if a==b %}
    
    def replacement(match):
        tag_content = match.group(1)
        # Add spaces around == if they are missing
        tag_content = re.sub(r'(?<!\s)==', ' ==', tag_content)
        tag_content = re.sub(r'==(?!\s)', '== ', tag_content)
        # Normalize spaces
        tag_content = re.sub(r'\s*==\s*', ' == ', tag_content)
        
        # Do the same for !=
        tag_content = re.sub(r'(?<!\s)!=', ' !=', tag_content)
        tag_content = re.sub(r'!=(?!\s)', '!= ', tag_content)
        tag_content = re.sub(r'\s*!=\s*', ' != ', tag_content)
        
        # Fix split endif tags if any (e.g. {% 
        # endif %})
        # This is harder with regex on the inner part, but let's just normalize the whole tag
        tag_content = re.sub(r'\s+', ' ', tag_content).strip()
        
        return '{% ' + tag_content + ' %}'

    # Fix {% ... %} tags
    content = re.sub(r'\{%\s*(.*?)\s*%\}', replacement, content, flags=re.DOTALL)
    
    return content

template_dir = r'c:\Users\Jordy\thresia\scrap_project\scrapp_project\scrapp\templates\scrapp'

for root, dirs, files in os.walk(template_dir):
    for file in files:
        if file.endswith('.html'):
            filepath = os.path.join(root, file)
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            new_content = fix_django_tags(content)
            
            if new_content != content:
                print(f"Fixing {file}...")
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(new_content)
            else:
                print(f"No changes needed for {file}.")
