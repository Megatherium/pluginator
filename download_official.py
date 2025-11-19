import json
import requests
import os
import time
from bs4 import BeautifulSoup

def extract_text_from_html(html_content):
    soup = BeautifulSoup(html_content, 'lxml')
    # Remove unwanted tags
    for tag in soup(['script', 'style', 'nav', 'header', 'footer', 'aside']):
        tag.decompose()
    # Get text
    text = soup.get_text()
    # Clean up whitespace
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    return '\n'.join(lines)

def main():
    with open('docs/neovim_references/urls.json', 'r') as f:
        urls = json.load(f)

    os.makedirs('docs/neovim_references/official', exist_ok=True)

    for url in urls['official']:
        # Filename from URL
        filename = url.split('/')[-1].replace('.html', '.txt')
        if not filename.endswith('.txt'):
            filename += '.txt'
        path = f'docs/neovim_references/official/{filename}'
        if os.path.exists(path):
            print(f"Already exists: {path}")
            continue
        try:
            print(f"Downloading {url}")
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            text = extract_text_from_html(response.content)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(text)
            print(f"Saved to {path}")
            time.sleep(1)  # Be polite
        except Exception as e:
            print(f"Error downloading {url}: {e}")

if __name__ == '__main__':
    main()