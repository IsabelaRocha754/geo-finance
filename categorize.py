from difflib import get_close_matches

KEYWORDS = {
    "uber": "transport",
    "uber eats": "food",
    "ifood": "food",
    "mercado": "groceries",
}

def categorize(title):
    for keyword in sorted(KEYWORDS, key=len, reverse=True):
        if keyword in title:
            return KEYWORDS[keyword]
        
    matches = get_close_matches(title, KEYWORDS.keys(), n=1, cutoff=0.75)
    if matches:
        return KEYWORDS[matches[0]]

    return "uncategorized"


if __name__ == "__main__":
    print(categorize("uber"))
    print(categorize("uber eats"))
    print(categorize("uber centro"))
    print(categorize("yber"))
    print(categorize("xyz"))