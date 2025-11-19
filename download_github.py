import json
import requests
import os
import time

def main():
    with open('docs/neovim_references/urls.json', 'r') as f:
        urls = json.load(f)

    for category, url_list in urls.items():
        os.makedirs(f'docs/neovim_references/{category}', exist_ok=True)
        for url in url_list:
            if 'github.com' in url:
                # Parse owner/repo
                parts = url.split('/')
                owner = parts[-2]
                repo = parts[-1]
                filename = f'{owner}-{repo}.md'
                path = f'docs/neovim_references/{category}/{filename}'
                if os.path.exists(path):
                    print(f"Already exists: {path}")
                    continue
                try:
                    # Try main branch first
                    raw_url = f'https://raw.githubusercontent.com/{owner}/{repo}/main/README.md'
                    print(f"Downloading {raw_url}")
                    response = requests.get(raw_url, timeout=10)
                    if response.status_code == 404:
                        # Try master branch
                        raw_url = f'https://raw.githubusercontent.com/{owner}/{repo}/master/README.md'
                        response = requests.get(raw_url, timeout=10)
                    response.raise_for_status()
                    text = response.text
                    with open(path, 'w', encoding='utf-8') as f:
                        f.write(text)
                    print(f"Saved to {path}")
                    time.sleep(1)  # Be polite
                except Exception as e:
                    print(f"Error downloading {url}: {e}")

if __name__ == '__main__':
    main()