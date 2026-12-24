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

const incomeForm = document.querySelector("#income-form");
const incomeInput = document.querySelector("#income");
const incomeCard = document.querySelector("#income-card");
const balance = document.querySelector("#balance");

let percentLeft = 0;

// writes the percentage in the hole of the doughnut
const centerText = {
    id: "centerText",
    afterDraw(chart) {
        const slice = chart.getDatasetMeta(0).data[0];
        if (!slice) return;

        const { ctx } = chart;
        ctx.save();
        ctx.fillStyle = "#1d1b19";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.font = '800 40px "Bricolage Grotesque", system-ui, sans-serif';
        ctx.fillText(`${percentLeft}%`, slice.x, slice.y - 8);
        ctx.font = '600 15px "Bricolage Grotesque", system-ui, sans-serif';
        ctx.fillText(T.left.toLowerCase(), slice.x, slice.y + 22);
        ctx.restore();
    },
};

const incomeChart = new Chart(document.querySelector("#income-chart"), {
    type: "doughnut",
    plugins: [centerText],
    data: {
        labels: [T.spent, T.left],
        datasets: [{
            data: [],
            backgroundColor: ["#f2592d", "#52cc92"],
            borderColor: "#1d1b19",
            borderWidth: 2,
        }],
    },
    options: { cutout: "65%", plugins: { legend: { position: "bottom" } } },
});

function showIncome(spent, income) {
    incomeCard.hidden = income === 0;
    balance.textContent = "";
    incomeInput.value = "";
    if (income === 0) return;

    const left = income - spent;
    incomeInput.value = (income / 100).toLocaleString(LANG, { minimumFractionDigits: 2 });
    balance.textContent = left >= 0
        ? `${T.left}: ${money(left)}`
        : `${T.over}: ${money(-left)}`;

    percentLeft = Math.max(Math.round((left / income) * 100), 0);
    incomeChart.data.datasets[0].data = [spent / 100, Math.max(left, 0) / 100];
    incomeChart.update();
}

incomeForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const response = await fetch("/api/income", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ month: monthInput.value, amount: incomeInput.value }),
    });

    if (!response.ok) {
        const data = await response.json();
        alert(data.error);
        return;
    }

    loadSummary();
});

function monthName(month) {
    const [year, number] = month.split("-");
    return new Date(year, number - 1).toLocaleDateString(LANG, { month: "short", year: "numeric" });
}

async function loadSummary() {
    const response = await fetch(`/api/summary?month=${monthInput.value}`);
    const summary = await response.json();
    summary.by_month = summary.by_month.slice(-12); // only the last 12 months

    const cents = summary.by_category.reduce((sum, row) => sum + row.total_cents, 0);
    total.textContent = `${T.total}: ${money(cents)}`;
    showIncome(cents, summary.income_cents);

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
