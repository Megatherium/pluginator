import os
from bs4 import BeautifulSoup

def clean_text(text):
    # Try to parse as HTML and extract text to remove HTML tags
    try:
        soup = BeautifulSoup(text, 'html.parser')
        text = soup.get_text()
    except Exception:
        pass  # If not HTML, proceed with original text
    # Split into lines, strip each, remove empty lines, join with \n
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    return '\n'.join(lines)

def main():
    for root, dirs, files in os.walk('docs/neovim_references'):
        for file in files:
            if file.endswith(('.txt', '.md')):
                path = os.path.join(root, file)
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    cleaned = clean_text(content)
                    with open(path, 'w', encoding='utf-8') as f:
                        f.write(cleaned)
                    print(f"Cleaned {path}")
                except Exception as e:
                    print(f"Error cleaning {path}: {e}")

if __name__ == '__main__':
    main()