const API_BASE = "http://127.0.0.1:8000";
const API_BASE = "http://127.0.0.1:8000";

let chart = null;
let plants = [];

const $ = (id) => document.getElementById(id);

const number = (value) =>
    Number(value ?? 0).toLocaleString("en-IN", {
        maximumFractionDigits: 2
    });

function showMessage(message, isError = false) {
    $("message").textContent = message;
    $("message").style.color = isError ? "#dc2626" : "#64748b";
}

async function api(path) {
    const response = await fetch(`${API_BASE}${path}`);

    if (!response.ok) {
        throw new Error(`API Error: ${response.status}`);
    }

    return response.json();
}

// LOAD ALL REGISTERED PLANTS
async function loadPlants() {
    try {
        showMessage("Loading solar plants...");

        const data = await api("/plants");

        plants = data.plants || [];

        $("plantCount").textContent = data.total_plants;

        $("plants").innerHTML = plants.map(plant => `
            <article class="plant-card" data-id="${plant.plant_id}">
                <h3>${plant.plant_name}</h3>
                <p>${plant.plant_code}</p>
                <p>Region: ${plant.region_name || "Unassigned"}</p>
                <button class="secondary">View Analysis →</button>
            </article>
        `).join("");

        document.querySelectorAll(".plant-card").forEach(card => {
            card.addEventListener("click", () => {
                loadPlant(card.dataset.id);
            });
        });

        showMessage(`${plants.length} solar plants loaded successfully.`);

        // Load first plant automatically
        if (plants.length > 0) {
            await loadPlant(plants[0].plant_id);
        }

    } catch (error) {
        showMessage(error.message, true);
    }
}

// LOAD SELECTED PLANT ANALYSIS
async function loadPlant(plantId) {
    try {
        showMessage("Loading plant analysis...");

        const [analysis, deviationData] = await Promise.all([
            api(`/plants/${plantId}/analysis`),
            api(`/plants/${plantId}/deviations`)
        ]);

        const performance = analysis.performance;
        const counts = analysis.deviations;

        // Dashboard statistics
        $("predictionCount").textContent =
            number(performance.total_predictions);

        $("normalCount").textContent =
            number(counts.normal);

        $("investigateCount").textContent =
            number(counts.investigate);

        // Analysis panel
        $("plantTitle").textContent =
            analysis.plant_name;

        $("totalPredictions").textContent =
            number(performance.total_predictions);

        $("mae").textContent =
            number(performance.mae);

        $("rmse").textContent =
            number(performance.rmse);

        $("deviationCounts").textContent =
            `${counts.normal} / ${counts.investigate}`;

        // Show analysis section
        $("analysisPanel").classList.remove("hidden");

        // Draw chart
        renderChart(counts.normal, counts.investigate);

        // Display flagged records
        renderDeviations(deviationData.deviations || []);

        showMessage(`${analysis.plant_name} analysis loaded successfully.`);

    } catch (error) {
        showMessage(error.message, true);
    }
}

// DRAW DEVIATION CHART
function renderChart(normal, investigate) {
    if (chart) {
        chart.destroy();
    }

    chart = new Chart($("deviationChart"), {
        type: "doughnut",

        data: {
            labels: ["Normal", "Investigate"],

            datasets: [{
                data: [normal, investigate],
                backgroundColor: ["#27a889", "#e6a23c"],
                borderWidth: 0
            }]
        },

        options: {
            responsive: true,

            plugins: {
                legend: {
                    position: "bottom"
                },

                title: {
                    display: true,
                    text: "Prediction Classification"
                }
            }
        }
    });
}

// DISPLAY DEVIATION RECORDS
function renderDeviations(rows) {
    $("deviationRows").innerHTML = rows.length
        ? rows.map(row => `
            <tr>
                <td>${row.recorded_at}</td>
                <td>${number(row.actual_ac_power)}</td>
                <td>${number(row.predicted_ac_power)}</td>
                <td>${number(row.absolute_error)}</td>
                <td>
                    <span class="tag">
                        ${row.deviation}
                    </span>
                </td>
            </tr>
        `).join("")

        : `<tr>
            <td colspan="5">No deviations found.</td>
           </tr>`;
}

// CLOSE ANALYSIS
$("closeAnalysis").addEventListener("click", () => {
    $("analysisPanel").classList.add("hidden");
});

// REFRESH DASHBOARD
$("refreshBtn").addEventListener("click", () => {
    loadPlants();
});

// START APPLICATION
loadPlants();
