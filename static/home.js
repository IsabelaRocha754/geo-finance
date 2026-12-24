const form = document.querySelector("#expense-form");
const input = document.querySelector("#expense-input");
const messages = document.querySelector("#messages");

function addMessage(text) {
    const p = document.createElement("p");
    p.textContent = text;
    messages.append(p);
}

let categories = [];

async function loadCategories() {
    const response = await fetch("/api/categories");
    categories = await response.json();
}

loadCategories();

function askCategory(expense) {
    const div = document.createElement("div");

    for (const category of categories) {
        if (category.name === "uncategorized") continue;

        const button = document.createElement("button");
        button.type = "button";
        button.textContent = categoryName(category.name);

        button.addEventListener("click", async () => {
            const response = await fetch(`/api/expenses/${expense.id}`, {
                method: "PATCH",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ category_id: category.id }),
            });

            if (!response.ok) {
                addMessage(T.save_error);
                return;
            }

            div.remove();
            addMessage(`${expense.title} ${T.saved_as} ${categoryName(category.name)}`);
        });

        div.append(button);
    }

    messages.append(div);
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const response = await fetch("/api/expenses", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: input.value }),
    });
    const data = await response.json();

    if (!response.ok) {
        addMessage(data.error);
        return;
    }

    addMessage(`${data.title}, ${money(data.amount_cents)}, ${categoryName(data.category)}`);
    input.value = "";

    if (data.category === "uncategorized") {
        askCategory(data);
    }
});
