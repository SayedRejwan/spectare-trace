import requests

def search_alias(username):
    if not username:
        return {}

    platforms = {
        "github.com": "https://github.com/{}",
        "twitter.com": "https://twitter.com/{}",
        "reddit.com": "https://www.reddit.com/user/{}",
        "medium.com": "https://medium.com/@{}"
    }

    results = {}
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"}

    for p, url_template in platforms.items():
        url = url_template.format(username)
        try:
            res = requests.get(url, headers=headers, timeout=5)
            # Twitter and some others might return 200 for non-existent users if they load a SPA,
            # but this is a simple check per original logic, just handling 404s.
            results[p] = res.status_code == 200
        except requests.exceptions.RequestException:
            results[p] = False

    return results
