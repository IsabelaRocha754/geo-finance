const monthInput = document.querySelector("#month");
const total = document.querySelector("#total");

Chart.defaults.font.family = '"Bricolage Grotesque", system-ui, sans-serif';
Chart.defaults.font.size = 14;
Chart.defaults.color = "#1d1b19";
Chart.defaults.locale = LANG;

function createChart(selector, color) {
    return new Chart(document.querySelector(selector), {
        type: "bar",
        data: {
            labels: [],
            datasets: [{
                label: "R$",
                data: [],
                backgroundColor: color,
                borderColor: "#1d1b19",
                borderWidth: 2,
                maxBarThickness: 90,
            }],
        },
        options: {
            plugins: { legend: { display: false } },
            scales: {
                x: { grid: { display: false } },
                y: { grid: { color: "#1d1b1922" } },
            },
        },
    });
}

const categoryChart = createChart("#category-chart", "#f2592d");
const monthChart = createChart("#month-chart", "#52cc92");

function monthName(month) {
    const [year, number] = month.split("-");
    return new Date(year, number - 1).toLocaleDateString(LANG, { month: "short", year: "numeric" });
}

async function loadSummary() {
    const response = await fetch(`/api/summary?month=${monthInput.value}`);
    const summary = await response.json();

    const cents = summary.by_category.reduce((sum, row) => sum + row.total_cents, 0);
    total.textContent = `${T.total}: ${money(cents)}`;

    categoryChart.data.labels = summary.by_category.map((row) => categoryName(row.category));
    categoryChart.data.datasets[0].data = summary.by_category.map((row) => row.total_cents / 100);
    categoryChart.update();

    monthChart.data.labels = summary.by_month.map((row) => monthName(row.month));
    monthChart.data.datasets[0].data = summary.by_month.map((row) => row.total_cents / 100);
    monthChart.update();
}

const now = new Date();
monthInput.value = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}`;
monthInput.addEventListener("change", loadSummary);
loadSummary();
