import os
import requests
import base64
import re


def parse_github_url(url: str):
    m = re.match(r'https?://github\.com/([^/]+)/([^/]+)', url)
    if not m:
        return None
    owner = m.group(1)
    repo = m.group(2).rstrip('.git')
    return owner, repo


def fetch_repo_files(repo_url: str):
    parsed = parse_github_url(repo_url)
    if not parsed:
        return {}
    owner, repo = parsed
    token = os.getenv('GITHUB_TOKEN')
    headers = {}
    if token:
        headers['Authorization'] = f'token {token}'
    repo_api = f"https://api.github.com/repos/{owner}/{repo}"
    # Try GitHub API first (may be rate-limited)
    try:
        r = requests.get(repo_api, headers=headers, timeout=10)
        if r.status_code == 200:
            default_branch = r.json().get("default_branch", "main")
            tree_url = f"https://api.github.com/repos/{owner}/{repo}/git/trees/{default_branch}?recursive=1"
            r2 = requests.get(tree_url, headers=headers, timeout=20)
            if r2.status_code == 200:
                tree = r2.json().get("tree", [])
                files = {}
                exts = ('.py', '.js', '.ts', '.java')
                for item in tree:
                    if item.get("type") == "blob":
                        path = item.get("path")
                        if path and path.endswith(exts):
                            blob_url = item.get("url")
                            br = requests.get(blob_url, headers=headers, timeout=10)
                            if br.status_code == 200:
                                j = br.json()
                                content = base64.b64decode(j.get("content", "")).decode('utf-8', errors='ignore')
                                files[path] = content
                return files
    except Exception:
        pass

    # Fallback: download repository archive (no API auth required) and extract files
    import io, zipfile
    exts = ('.py', '.js', '.ts', '.java')
    branches_to_try = ['main', 'master']
    files = {}
    for branch in branches_to_try:
        try:
            zip_url = f"https://github.com/{owner}/{repo}/archive/refs/heads/{branch}.zip"
            zr = requests.get(zip_url, timeout=30)
            if zr.status_code != 200:
                continue
            z = zipfile.ZipFile(io.BytesIO(zr.content))
            for zi in z.infolist():
                if zi.is_dir():
                    continue
                name = zi.filename
                # archived files are under {repo}-{branch}/path
                parts = name.split('/', 1)
                if len(parts) == 2:
                    path = parts[1]
                else:
                    path = parts[0]
                if path.endswith(exts):
                    try:
                        with z.open(zi) as fh:
                            b = fh.read()
                            try:
                                content = b.decode('utf-8')
                            except Exception:
                                content = b.decode('latin-1', errors='ignore')
                            files[path] = content
                    except Exception:
                        continue
            if files:
                return files
        except Exception:
            continue

    return files
