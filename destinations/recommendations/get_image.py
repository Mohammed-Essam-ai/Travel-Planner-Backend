import requests

def get_place_image(name, address):
    url = "https://commons.wikimedia.org/w/api.php"
    params = {
        "action": "query",
        "generator": "search",
        "gsrsearch": f"{name} {address}",
        "gsrnamespace": 6,
        "gsrlimit": 1,
        "prop": "imageinfo",
        "iiprop": "url",
        "iiurlwidth": 800,
        "format": "json"
    }
    response = requests.get(
        url,
        params=params,
        headers={"User-Agent": "TravelPlanner/1.0"},
        timeout=15
    )
    response.raise_for_status()
    pages = response.json().get("query", {}).get("pages", {})
    if not pages:
        return None
    image = next(iter(pages.values()))
    print('###################################################')
    print(image["imageinfo"][0].get("thumburl"))
    return image["imageinfo"][0].get("thumburl")
