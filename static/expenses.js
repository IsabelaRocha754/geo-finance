const filters = document.querySelector("#filters");
const tbody = document.querySelector("#rows");

async function loadCategories() {
    const response = await fetch("/api/categories");
    for (const category of await response.json()) {
        // shows the translated name, but sends the original one to the API
        filters.elements.category.append(new Option(categoryName(category.name), category.name));
    }
}

function formatDate(date) {
    return LANG === "pt-BR" ? date.split("-").reverse().join("/") : date;
}

async function loadExpenses() {
    const params = new URLSearchParams(new FormData(filters));
    const response = await fetch(`/api/expenses?${params}`);
    const expenses = await response.json();

    tbody.replaceChildren();

    for (const expense of expenses) {
        const tr = document.createElement("tr");
        const cells = [
            formatDate(expense.date),
            expense.title,
            categoryName(expense.category),
            money(expense.amount_cents),
        ];

        for (const text of cells) {
            const td = document.createElement("td");
            td.textContent = text;
            tr.append(td);
        }

        const td = document.createElement("td");
        const button = document.createElement("button");
        button.type = "button";
        button.textContent = T.delete;

        button.addEventListener("click", async () => {
            if (!confirm(`${T.delete} ${expense.title}?`)) return;

            const response = await fetch(`/api/expenses/${expense.id}`, {
                method: "DELETE",
            });

            if (!response.ok) {
                alert(T.delete_error);
                return;
            }

            loadExpenses();
        });

        td.append(button);
        tr.append(td);
        tbody.append(tr);
    }
}

filters.addEventListener("change", loadExpenses);
loadCategories();
loadExpenses();
