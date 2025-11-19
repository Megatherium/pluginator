import os
import mimetypes
import re

def main():
    issues = []
    html_tag_pattern = re.compile(r'<[^>]+>')
    for root, dirs, files in os.walk('docs/neovim_references'):
        for file in files:
            path = os.path.join(root, file)
            try:
                mime = mimetypes.guess_type(path)[0]
                if not mime or not mime.startswith('text/'):
                    if not path.endswith('urls.json'):  # Allow JSON for metadata
                        issues.append(f"Non-text file: {path} ({mime})")
                with open(path, 'r', encoding='utf-8') as f:
                    content = f.read()
                if not content.strip():
                    issues.append(f"Empty file: {path}")
                if len(content) < 100:
                    issues.append(f"Too short: {path} ({len(content)} chars)")
                # Check for actual HTML tags
                if html_tag_pattern.search(content):
                    issues.append(f"HTML tags found: {path}")
            except Exception as e:
                issues.append(f"Error reading {path}: {e}")
    if issues:
        print("Issues found:")
        for issue in issues:
            print(issue)
    else:
        print("All files verified successfully.")

if __name__ == '__main__':
    main()