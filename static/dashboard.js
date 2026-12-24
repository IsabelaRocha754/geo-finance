const monthInput = document.querySelector("#month");
const total = document.querySelector("#total");

function createBarChart(selector) {
    return new Chart(document.querySelector(selector), {
        type: "bar",
        data: {labels: [], datasets: [{label: "R$", data: []}]},
        options: {plugins: {legend: {display: false}}},
    });
}

function createLineChart(selector) {
    return new Chart(document.querySelector(selector), {
        type: "line",
        data: {labels: [], datasets: [{label: "R$", data: []}]},
        options: {plugins: {legend: {display: false}}},
    });
}


const categoryChart = createBarChart("#category-chart");
const monthChart = createLineChart("#month-chart");

async function loadSummary() {
    const response = await fetch(`/api/summary?month=${monthInput.value}`);
    const summary = await response.json();

    const cents = summary.by_category.reduce((sum, row) => sum + row.total_cents, 0);
    total.textContent = `Total: R$ ${(cents / 100).toFixed(2)}`;

    categoryChart.data.labels = summary.by_category.map((row) => row.category);
    categoryChart.data.datasets[0].data = summary.by_category.map((row) => row.total_cents / 100);
    categoryChart.update();

    monthChart.data.labels = summary.by_month.map((row) => row.month);
    monthChart.data.datasets[0].data = summary.by_month.map((row) => row.total_cents / 100);
    monthChart.update();
}

const now = new Date();
monthInput.value = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}`;
monthInput.addEventListener("change", loadSummary);
loadSummary();