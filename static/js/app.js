// EcoShield frontend integration - uses the existing Flask APIs and trained models.
document.addEventListener("DOMContentLoaded", () => {
    const charts = {};

    async function getJSON(url) {
        const response = await fetch(url);
        const body = await response.json().catch(() => ({}));
        if (!response.ok) throw new Error(body.error || `Request failed (${response.status})`);
        return body;
    }

    async function postJSON(url, payload) {
        const response = await fetch(url, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });
        const body = await response.json().catch(() => ({}));
        if (!response.ok) throw new Error(body.error || `Request failed (${response.status})`);
        return body;
    }

    function setText(id, value) {
        const element = document.getElementById(id);
        if (element) element.textContent = value;
    }

    function showMessage(id, message, isError = false) {
        const element = document.getElementById(id);
        if (!element) return;
        element.replaceChildren();
        const paragraph = document.createElement("p");
        paragraph.textContent = message;
        if (isError) paragraph.classList.add("error-message");
        element.appendChild(paragraph);
    }

    function showResult(id, heading, rows, note) {
        const box = document.getElementById(id);
        if (!box) return;
        box.replaceChildren();
        const title = document.createElement("strong");
        title.textContent = heading;
        box.appendChild(title);
        const list = document.createElement("ul");
        rows.forEach(([label, value]) => {
            const item = document.createElement("li");
            item.textContent = `${label}: ${value}`;
            list.appendChild(item);
        });
        box.appendChild(list);
        if (note) {
            const noteElement = document.createElement("p");
            noteElement.className = "metric-note";
            noteElement.textContent = note;
            box.appendChild(noteElement);
        }
    }

    function normalizedKey(key) {
        return String(key).toLowerCase().replace(/[^a-z0-9]/g, "");
    }

    function readField(row, candidates) {
        if (!row || typeof row !== "object") return undefined;
        const keys = Object.keys(row);
        for (const candidate of candidates) {
            const found = keys.find(key => normalizedKey(key) === normalizedKey(candidate));
            if (found !== undefined) return row[found];
        }
        return undefined;
    }

    function readNumber(row, candidates) {
        let value = readField(row, candidates);
        if (value === undefined && row && typeof row === "object") {
            const wanted = candidates.map(normalizedKey);
            const fallbackKey = Object.keys(row).find(key => wanted.some(term => normalizedKey(key).includes(term)));
            if (fallbackKey !== undefined) value = row[fallbackKey];
        }
        if (value === null || value === undefined || value === "") return null;
        const number = Number(value);
        return Number.isFinite(number) ? number : null;
    }

    function createChart(id, config) {
        const canvas = document.getElementById(id);
        if (!canvas || typeof Chart === "undefined") return;
        if (charts[id]) charts[id].destroy();
        charts[id] = new Chart(canvas, config);
    }

    function chartError(id, message) {
        const canvas = document.getElementById(id);
        if (!canvas) return;
        const parent = canvas.parentElement;
        let note = parent.querySelector(".chart-error");
        if (!note) {
            note = document.createElement("p");
            note.className = "chart-error metric-note";
            parent.appendChild(note);
        }
        note.textContent = message;
    }

    async function loadRainfall() {
    try {
        const response = await getJSON("/api/rainfall");

        const rows = Array.isArray(response.monthly_summary)
            ? response.monthly_summary
            : [];

        if (!rows.length) {
            throw new Error("No rainfall records available.");
        }

        const monthNames = [
            "Jan", "Feb", "Mar", "Apr",
            "May", "Jun", "Jul", "Aug",
            "Sep", "Oct", "Nov", "Dec"
        ];

        const sortedRows = [...rows].sort(
            (a, b) => Number(a.month) - Number(b.month)
        );

        const labels = sortedRows.map(row =>
            monthNames[Number(row.month) - 1] || String(row.month)
        );

        const rainfallValues = sortedRows.map(row =>
            Number(row.average_rainfall)
        );

        if (rainfallValues.some(value => !Number.isFinite(value))) {
            throw new Error("Invalid rainfall values received.");
        }

        createChart("environmentChart", {
            type: "line",

            data: {
                labels: labels,

                datasets: [{
                    label: "Average Historical Daily Rainfall (mm/day)",
                    data: rainfallValues,
                    borderColor: "#159b62",
                    backgroundColor: "rgba(21,155,98,0.12)",
                    fill: true,
                    tension: 0.3,
                    pointRadius: 4
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,

                interaction: {
                    mode: "index",
                    intersect: false
                },

                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: "Average rainfall (mm/day)"
                        }
                    },

                    x: {
                        title: {
                            display: true,
                            text: "Month"
                        }
                    }
                }
            }
        });

        const anomalyRows = Array.isArray(response.anomaly_events)
            ? response.anomaly_events
            : [];

        setText(
            "rainfallAlertText",
            `${anomalyRows.length} example rainfall anomaly records returned by the API. These are historical anomalies, not flood forecasts.`
        );

    } catch (error) {
        chartError(
            "environmentChart",
            `Rainfall chart unavailable: ${error.message}`
        );
    }
}

    async function loadGroundwater() {
        try {
            const response = await getJSON("/api/groundwater");
            const rows = Array.isArray(response.data) ? response.data : [];
            const byYear = new Map();
            rows.forEach(row => {
                const year = readNumber(row, ["year"]);
                const level = readNumber(row, ["groundwater_level"]);
                if (year === null || level === null) return;
                if (!byYear.has(year)) byYear.set(year, []);
                byYear.get(year).push(level);
            });
            const years = [...byYear.keys()].sort((a, b) => a - b);
            const averages = years.map(year => {
                const values = byYear.get(year);
                return values.reduce((sum, value) => sum + value, 0) / values.length;
            });
            if (!years.length) throw new Error("No usable year/groundwater_level records were returned.");
            createChart("groundwaterChart", {
                type: "line",
                data: { labels: years, datasets: [{ label: "Average groundwater depth (m BGL)", data: averages, borderColor: "#3988ed", backgroundColor: "rgba(57,136,237,0.12)", fill: true, tension: 0.25 }] },
                options: { responsive: true, maintainAspectRatio: false, scales: { y: { title: { display: true, text: "Metres below ground level (m BGL)" } }, x: { title: { display: true, text: "Year" } } }, plugins: { tooltip: { callbacks: { afterBody: () => "Higher values mean a deeper water table." } } } }
            });
            const tableBody = document.getElementById("groundwaterTableBody");
            if (tableBody) {
                tableBody.replaceChildren();
                rows.slice(0, 12).forEach(row => {
                    const tr = document.createElement("tr");
                    const station = readField(row, ["Station", "station"]) ?? "—";
                    const year = readField(row, ["year"]) ?? "—";
                    const level = readNumber(row, ["groundwater_level"]);
                    [station, year, level === null ? "—" : level.toFixed(2)].forEach(value => {
                        const td = document.createElement("td");
                        td.textContent = String(value);
                        tr.appendChild(td);
                    });
                    tableBody.appendChild(tr);
                });
            }
            setText("groundwaterAlertText", `${rows.length} historical station-year records are available. The chart shows the yearly average across stations; a rising depth value indicates a deeper water table.`);
        } catch (error) {
            chartError("groundwaterChart", `Groundwater chart unavailable: ${error.message}`);
            const tableBody = document.getElementById("groundwaterTableBody");
            if (tableBody) {
                const row = document.createElement("tr");
                const cell = document.createElement("td");
                cell.colSpan = 3;
                cell.textContent = `Could not load groundwater records: ${error.message}`;
                row.appendChild(cell);
                tableBody.replaceChildren(row);
            }
        }
    }

    async function loadEnvironmentalRisk() {
        try {
            const data = await getJSON("/api/environmental-risk");
            const worsening = Number(data.stations_with_increasing_groundwater_depth) || 0;
            const total = Number(data.stations_analysed) || 0;
            const other = Math.max(0, total - worsening);
            setText("environmentalAlertsValue", String(data.unusual_rainfall_events ?? "—"));
            setText("depletionRiskValue", `${Number(data.groundwater_worsening_percentage || 0).toFixed(1)}%`);
            const progress = document.getElementById("groundwaterProgress");
            if (progress) progress.style.width = `${Math.max(0, Math.min(100, Number(data.groundwater_worsening_percentage) || 0))}%`;
            setText("riskRainfallCount", String(data.unusual_rainfall_events ?? "—"));
            setText("riskStationsCount", String(total));
            setText("riskWorseningCount", `${worsening} of ${total}`);
            setText("riskPriorityBadge", `${data.monitoring_priority || "Unknown"} priority`);
            setText("riskNote", data.note || "Prototype monitoring indicator.");
            showResult("environmentPredictionResult", `Monitoring priority: ${data.monitoring_priority || "Unknown"}`, [
                ["Analysis period", data.analysis_period || "—"],
                ["Unusual rainfall events", data.unusual_rainfall_events ?? "—"],
                ["Groundwater stations analysed", total],
                ["Stations with increasing groundwater depth", `${worsening} of ${total}`],
                ["Groundwater worsening", `${Number(data.groundwater_worsening_percentage || 0).toFixed(2)}%`]
            ], data.note || "Prototype monitoring indicator, not an official warning.");
            setText("rainfallAlertText", `${data.unusual_rainfall_events} unusual rainfall events were identified during ${data.analysis_period}. This is historical anomaly activity, not a flood forecast.`);
            setText("groundwaterAlertText", `${worsening} of ${total} analysed stations showed increasing groundwater depth during the selected period.`);
            createChart("threatChart", {
                type: "doughnut",
                data: { labels: ["Increasing depth", "Other observed trends"], datasets: [{ data: [worsening, other], backgroundColor: ["#ed70a9", "#159b62"], borderWidth: 0 }] },
                options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { position: "bottom" }, tooltip: { callbacks: { label: context => `${context.label}: ${context.raw} station(s)` } } } }
            });
        } catch (error) {
            showMessage("environmentPredictionResult", `Could not load environmental assessment: ${error.message}`, true);
        }
    }

    async function loadExtraction() {
        try {
            const response = await getJSON("/api/extraction");
            const rows = Array.isArray(response.historical_data) ? response.historical_data : [];
            const labels = [];
            const extraction = [];
            const availability = [];
            rows.forEach(row => {
                const year = readField(row, ["year"]);
                const ex = readNumber(row, ["extraction_index"]);
                const av = readNumber(row, ["availability_index"]);
                if (year !== undefined && ex !== null && av !== null) {
                    labels.push(String(year)); extraction.push(ex); availability.push(av);
                }
            });
            if (!labels.length) throw new Error("No recognised year/extraction_index/availability_index fields were returned.");
            const projection = response.projection_2026 || {};
            labels.push("2026 (projection)");
            extraction.push(readNumber(projection, ["extraction_index"]));
            availability.push(readNumber(projection, ["availability_index"]));
            createChart("extractionChart", {
                type: "line",
                data: { labels, datasets: [
                    { label: "Extraction index", data: extraction, borderColor: "#9165df", tension: 0.25 },
                    { label: "Availability index", data: availability, borderColor: "#159b62", tension: 0.25 }
                ] },
                options: { responsive: true, maintainAspectRatio: false, scales: { y: { title: { display: true, text: "Synthetic index" } }, x: { title: { display: true, text: "Year" } } } }
            });
        } catch (error) {
            chartError("extractionChart", `Extraction chart unavailable: ${error.message}`);
        }
    }

    function setupWaterForm() {
        const form = document.getElementById("waterPredictionForm");
        if (!form) return;
        form.addEventListener("submit", async event => {
            event.preventDefault();
            const button = form.querySelector("button[type='submit']");
            const original = button.textContent;
            const raw = {
                month: document.getElementById("waterMonth").value,
                rainfall: document.getElementById("waterRainfall").value,
                previous_month_consumption: document.getElementById("waterConsumption").value,
                previous_3_month_average: document.getElementById("waterAverage3Months").value
            };
            if (Object.values(raw).some(value => value.trim() === "")) {
                showMessage("waterPredictionResult", "Please fill in all four fields.", true); return;
            }
            const payload = { month: Number(raw.month), rainfall: Number(raw.rainfall), previous_month_consumption: Number(raw.previous_month_consumption), previous_3_month_average: Number(raw.previous_3_month_average) };
            if (!Number.isInteger(payload.month) || payload.month < 1 || payload.month > 12 || [payload.rainfall, payload.previous_month_consumption, payload.previous_3_month_average].some(value => !Number.isFinite(value) || value < 0)) {
                showMessage("waterPredictionResult", "Enter a month from 1 to 12 and non-negative numeric values for the other fields.", true); return;
            }
            button.disabled = true; button.textContent = "Predicting…";
            try {
                const result = await postJSON("/api/water/forecast", payload);
                showResult("waterPredictionResult", "Water demand estimate", [["Predicted consumption", `${result.predicted_consumption} ${result.unit}`]], result.note);
            } catch (error) { showMessage("waterPredictionResult", error.message, true); }
            finally { button.disabled = false; button.textContent = original; }
        });
    }

    function setupTransactionForm() {
        const form = document.getElementById("transactionForm");
        if (!form) return;
        form.addEventListener("submit", async event => {
            event.preventDefault();
            const button = form.querySelector("button[type='submit']");
            const original = button.textContent;
            const amount = Number(document.getElementById("transactionAmount").value);
            const quantity = Number(document.getElementById("transactionQuantity").value);
            const frequency = Number(document.getElementById("transactionFrequency").value);
            if (![amount, quantity, frequency].every(Number.isFinite) || amount < 0 || quantity <= 0 || frequency < 0) {
                showMessage("transactionResult", "Enter a non-negative amount, a quantity greater than zero, and a non-negative frequency.", true); return;
            }
            button.disabled = true; button.textContent = "Analysing…";
            try {
                const result = await postJSON("/api/transactions/predict", { amount, resource_quantity: quantity, frequency });
                showResult("transactionResult", `Model result: ${result.prediction}`, [["Anomaly score", result.anomaly_score]], result.note);
            } catch (error) { showMessage("transactionResult", error.message, true); }
            finally { button.disabled = false; button.textContent = original; }
        });
    }

    async function loadDashboard() {
        try {
            const health = await getJSON("/api/health");
            setText("dataStatus", health.message || "Backend connected");
            setText("waterAvailabilityValue", "Ready");
            setText("suspiciousTransactionsValue", "Ready");
        } catch (error) {
            setText("dataStatus", "Backend connection unavailable");
            setText("waterAvailabilityValue", "Offline");
            setText("suspiciousTransactionsValue", "Offline");
        }
    }

    // Active sidebar navigation state.
    document.querySelectorAll(".nav-link").forEach(link => {
        link.addEventListener("click", () => {
            document.querySelectorAll(".nav-link").forEach(item => item.classList.remove("active"));
            link.classList.add("active");
        });
    });

    setupWaterForm();
    setupTransactionForm();
    loadDashboard();
    loadRainfall();
    loadGroundwater();
    loadEnvironmentalRisk();
    loadExtraction();
});
