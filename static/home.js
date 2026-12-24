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

function askcategory(expense) {
    const div = document.createElement("div");

    for (const category of categories) {
        if (category.name === "uncategorized") continue;

        const button = document.createElement("button");
        button.type = "button";
        button.textContent = category.name;

        button.addEventListener("click", async () => {
            const response = await fetch(`/api/expenses/${expense.id}`, {
                method: "PATCH",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({category_id: category.id}),
            });

            if (!response.ok) {
                addMessage("ERROR");
                return;
            }

            div.remove();
            addMessage(`${expense.title} saved as ${category.name}`);
        });
        
        div.append(button);
    }

    messages.append(div);
}


form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const response = await fetch("/api/expenses", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({text: input.value}),
    });
    const data = await response.json();

    if (response.ok === false) {
        addMessage(data.error);
        return;
    }

    const amount = (data.amount_cents / 100).toFixed(2);
    addMessage(`${data.title}, R$ ${amount}, ${data.category}`);
    input.value = "";

    if (data.category === "uncategorized") {
        askcategory(data);
    }
});