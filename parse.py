import re


def parse_cents(value):
    # accepts 14.99, 14,99, 1.500, 1.500,50 and 1,500.50
    if not re.fullmatch(r"\d+([.,]\d+)*", value):
        raise ValueError("not a valid amount")

    if re.fullmatch(r"\d{1,3}([.,]\d{3})+", value):
        # 3 digits after every separator: they are thousands (1.500 = 1500)
        return int(re.sub(r"[.,]", "", value)) * 100

    # otherwise, the last separator is the decimal one
    *whole, decimals = re.split(r"[.,]", value)
    if not whole:
        return int(decimals) * 100
    return round(float("".join(whole) + "." + decimals) * 100)


def parse(text):
    text = text.strip().lower()
    title, value = text.rsplit(maxsplit=1)
    return title, parse_cents(value)


if __name__ == "__main__":
    print(parse("yber 14.99"))
    print(parse("Uber Eats 32,50"))
    print(parse("  mercado 100 "))
    print(parse("mercado 1.500"))
    print(parse("mercado 1.500,50"))
