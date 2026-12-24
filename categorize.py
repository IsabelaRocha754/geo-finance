from difflib import get_close_matches

KEYWORDS = {
    "uber": "transport",
    "uber eats": "food",
    "ifood": "food",
    "mercado": "groceries",
}

def categorize(title, keywords):
    for keyword in sorted(keywords, key=len, reverse=True):
        if keyword in title:
            return keywords[keyword]
        
    matches = get_close_matches(title, keywords.keys(), n=1, cutoff=0.75)
    if matches:
        return keywords[matches[0]]

    return "uncategorized"


if __name__ == "__main__":
    print(categorize("uber", KEYWORDS))
    print(categorize("uber eats", KEYWORDS))
    print(categorize("uber centro",KEYWORDS))
    print(categorize("yber", KEYWORDS))
    print(categorize("xyz", KEYWORDS))