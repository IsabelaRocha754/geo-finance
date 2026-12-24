// Helpers used by every page. T (texts) and LANG come from the HTML.

function categoryName(name) {
    return T.categories[name] ?? name; // no translation? show the original
}

function money(cents) {
    return (cents / 100).toLocaleString(LANG, { style: "currency", currency: "BRL" });
}
