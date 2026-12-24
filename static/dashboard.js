const monthInput = document.querySelector("#month");
const total = document.querySelector("#total");

Chart.defaults.font.family = "Lora, Georgia, serif";
Chart.defaults.color = "#6f6256";

function createBarChart(selector, color) {
    return new Chart(document.querySelector(selector), {
        type: "bar",
        data: {
            labels: [], 
            datasets: [{label: "R$", data: [], backgroundColor: color, borderRadius: 6, maxBarThickness: 8}],
        },
        options: {
            plugins: {legend: {display: false}},
            scales: {x: {grid: {display: false}}, y: {grid: {color: "#e0d4bf"}}},
        },
    });
}

function createLineChart(selector, color) {
    return new Chart(document.querySelector(selector), {
        type: "line",
        data: {
            labels: [], 
            datasets: [{label: "R$", data: [], backgroundColor: color, borderRadius: 6}],
        },
        options: {
            plugins: {legend: {display: false}},
            scales: {x: {grid: {display: false}}, y: {grid: {color: "#e0d4bf"}}},
        },
    });
}


const categoryChart = createBarChart("#category-chart", "#c4673f");
const monthChart = createLineChart("#month-chart", "#8a9a7b");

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