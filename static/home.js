const form = document.querySelector("#expense-form");
const input = document.querySelector("#expense-input");
const messages = document.querySelector("#messages");

function addMessage(text) {
    const p = document.createElement("p");
    p.textContent = text;
    messages.append(p);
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
});