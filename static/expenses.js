const filters = document.querySelector("#filters");
const tbody = document.querySelector("#rows");

async function loadCategories() {
    const response = await fetch("/api/categories");
    for (const category of await response.json()) {
        filters.elements.category.append(new Option(category.name, category.name))
    }
}

async function loadExpenses() {
    const params = new URLSearchParams(new FormData(filters));
    const response = await fetch(`/api/expenses?${params}`);
    const expenses = await response.json();

    tbody.replaceChildren();

    for (const expense of expenses)  {
        const tr = document.createElement("tr");
        const amount = (expense.amount_cents / 100).toFixed(2);
        const cells = [expense.date, expense.title, expense.category, `R$ ${amount}`];

        for (const text of cells) {
            const td = document.createElement("td");
            td.textContent = text;
            tr.append(td);
        }

        const td = document.createElement("td");
        const button = document.createElement("button");
        button.type = "button";
        button.textContent = "Delete";

        button.addEventListener("click", async () => {
            if (!confirm(`Delete ${expense.title}?`)) return;

            const response = await fetch(`/api/expenses/${expense.id}`, {
                method: "DELETE",
            });

            if (!response.ok) {
                alert("Could not delete");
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