import requests
repos=['pallets/click','psf/requests','tiangolo/fastapi','kennethreitz/requests','mitsuhiko/jinja2']
for repo in repos:
    try:
        r=requests.get(f'https://api.github.com/repos/{repo}')
        if r.status_code!=200:
            print(repo,'repo_error', r.status_code)
            continue
        default=r.json().get('default_branch','main')
        r2=requests.get(f'https://api.github.com/repos/{repo}/git/trees/{default}?recursive=1')
        if r2.status_code!=200:
            print(repo,'tree_error', r2.status_code)
            continue
        tree=r2.json().get('tree',[])
        exts = ('.py','.js','.ts','.java')
        count=sum(1 for item in tree if item.get('type')=='blob' and item.get('path') and item.get('path').endswith(exts))
        print(repo,count)
    except Exception as e:
        print('error', repo, e)
