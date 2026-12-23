def parse(text):
    text = text.strip().lower()
    title, value = text.rsplit(maxsplit=1)

    valid_value = value.replace(",", ".")

    number = float(valid_value)
    cents = round(number * 100)

    return title, cents

if __name__ == "__main__":
    print(parse("yber 14.99"))
    print(parse("Uber Eats 32,50"))
    print(parse("  mercado 100 "))
    print(parse("uber  19.99"))