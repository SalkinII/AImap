let currentTemplateId = null;

document.addEventListener("DOMContentLoaded", () => {
    const urlParams = new URLSearchParams(window.location.search);
    currentTemplateId = urlParams.get("id");

    if (!currentTemplateId) {
        showError("Template ID not provided");
        return;
    }

    loadTemplateDetails();
});

/**
 * Load template details and mappings
 */
async function loadTemplateDetails() {
    const loadingIndicator = document.getElementById("loading-indicator");
    const detailsContent = document.getElementById("details-content");

    loadingIndicator.classList.remove("hidden");
    detailsContent.classList.add("hidden");

    try {
        // Use default 15 minute timeout for template details (multiple LLM calls)
        console.log(`Loading template: ${currentTemplateId}`);
        const data = await apiCall(
            `/api/template/${currentTemplateId}`,
            "GET"
        );

        console.log("Template data received:", data);
        displayTemplateInfo(data.template);
        displaySqlView(data.sql_view);
        displayDataPoints(data.template.data_points);
        displayMappings(data.mappings);

        detailsContent.classList.remove("hidden");
        setupEventListeners();
    } catch (error) {
        console.error("Error loading template:", error);
        const errorMsg = error.message || "Unknown error occurred";
        showError(`Failed to load template details: ${errorMsg}`);
    } finally {
        loadingIndicator.classList.add("hidden");
    }
}

/**
 * Display template information
 */
function displayTemplateInfo(template) {
    document.getElementById("template-title").textContent = template.template_id;
    document.getElementById("template-description").textContent =
        template.description || "No description provided";
}

/**
 * Display SQL view details
 */
function displaySqlView(sqlView) {
    document.getElementById("view-name").textContent = sqlView.name;
    document.getElementById("view-description").textContent =
        sqlView.description || "Generated SQL view for this template";
    document.getElementById("sql-code").textContent = sqlView.sql;

    // Display SQL columns
    const sqlColumnsContainer = document.getElementById("sql-columns");
    sqlColumnsContainer.innerHTML = "";

    sqlView.columns.forEach((col) => {
        const columnItem = document.createElement("div");
        columnItem.className = "column-item";
        columnItem.innerHTML = `
            <div class="item-name">${col.name}</div>
            <div class="item-type">${col.type}</div>
            ${col.description ? `<div class="item-desc">${col.description}</div>` : ""}
        `;
        sqlColumnsContainer.appendChild(columnItem);
    });
}

/**
 * Display openEHR data points
 */
function displayDataPoints(dataPoints) {
    const container = document.getElementById("openehr-datapoints");
    container.innerHTML = "";

    dataPoints.forEach((dp) => {
        const item = document.createElement("div");
        item.className = "datapoint-item";
        item.innerHTML = `
            <div class="item-name">${dp.name}</div>
            <div class="item-type">${dp.aql_path}</div>
            <div class="item-type">Type: ${dp.type}</div>
            ${dp.description ? `<div class="item-desc">${dp.description}</div>` : ""}
        `;
        container.appendChild(item);
    });
}

/**
 * Display mappings and generated code
 */
function displayMappings(mappings) {
    const container = document.getElementById("mappings-container");
    container.innerHTML = "";

    if (mappings.length === 0) {
        container.innerHTML =
            '<p style="color: var(--text-light);">No mappings generated for this template.</p>';
        return;
    }

    mappings.forEach((mapping, index) => {
        const item = document.createElement("div");
        item.className = "mapping-item";

        // SQL columns
        const sqlColumnsList = mapping.sql_columns
            .map((col) => `<div class="mapping-path">${col}</div>`)
            .join("");

        // OpenEHR paths
        const openehrPathsList = mapping.openehr_paths
            .map((path) => `<div class="mapping-path">${path}</div>`)
            .join("");

        item.innerHTML = `
            <h4 style="margin-top: 0; margin-bottom: 1rem; color: var(--primary-color);">Mapping ${index + 1}</h4>
            <div class="mapping-arrows">
                <div class="mapping-column">
                    <div class="mapping-column-label">SQL Columns</div>
                    <div class="mapping-items">${sqlColumnsList}</div>
                </div>
                <div class="mapping-arrow">→</div>
                <div class="mapping-column">
                    <div class="mapping-column-label">openEHR Paths</div>
                    <div class="mapping-items">${openehrPathsList}</div>
                </div>
            </div>
            <div class="code-preview">
                <pre><code>${escapeHtml(mapping.code.substring(0, 300))}${mapping.code.length > 300 ? "..." : ""}</code></pre>
            </div>
            <button class="btn-view-code" onclick="viewFullCode(${index}, \`${escapeHtml(mapping.code)}\`)">View Full Code →</button>
        `;

        container.appendChild(item);
    });
}

/**
 * View full code in modal
 */
function viewFullCode(index, code) {
    const modal = document.getElementById("code-modal");
    const codeElement = document.getElementById("full-code");

    codeElement.textContent = code;
    modal.classList.remove("hidden");

    // Store code for copy button
    window.currentCode = code;
}

/**
 * Close code modal
 */
function closeCodeModal() {
    document.getElementById("code-modal").classList.add("hidden");
}

/**
 * Copy SQL to clipboard
 */
function copySql() {
    const sql = document.getElementById("sql-code").textContent;
    copyToClipboard(sql);
}

/**
 * Copy full code to clipboard
 */
function copyFullCode() {
    if (window.currentCode) {
        copyToClipboard(window.currentCode);
    }
}

/**
 * Setup event listeners
 */
function setupEventListeners() {
    document.getElementById("export-btn").addEventListener("click", exportConfig);

    // Close modal on background click
    document.getElementById("code-modal").addEventListener("click", (e) => {
        if (e.target.id === "code-modal") {
            closeCodeModal();
        }
    });
}

/**
 * Export configuration as JSON
 */
async function exportConfig() {
    const exportBtn = document.getElementById("export-btn");
    const originalText = exportBtn.textContent;

    try {
        exportBtn.disabled = true;
        exportBtn.textContent = "Exporting...";

        // Use default 15 minute timeout for export (with LLM calls if needed)
        const data = await apiCall(`/api/export/${currentTemplateId}`, "GET");

        // Create download link
        const json = JSON.stringify(data, null, 2);
        const blob = new Blob([json], { type: "application/json" });
        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = url;
        link.download = `mapping-${currentTemplateId}-${new Date().getTime()}.json`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        URL.revokeObjectURL(url);

        showToast("Configuration exported successfully!", "success");
    } catch (error) {
        showToast(`Export failed: ${error.message}`, "error");
    } finally {
        exportBtn.disabled = false;
        exportBtn.textContent = originalText;
    }
}

/**
 * Show error message
 */
function showError(message) {
    const container = document.querySelector("main");
    container.innerHTML = `
        <div class="card" style="margin-top: 2rem; border-left: 4px solid var(--danger-color);">
            <h2 style="color: var(--danger-color);">Error</h2>
            <p>${message}</p>
            <a href="/" class="btn btn-primary">← Back to Home</a>
        </div>
    `;
}

/**
 * Escape HTML special characters
 */
function escapeHtml(text) {
    const map = {
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;",
    };
    return text.replace(/[&<>"']/g, (m) => map[m]);
}
