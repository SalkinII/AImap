/**
 * Update available models when provider changes
 */
async function updateModels() {
    const provider = document.getElementById("provider").value;
    const modelSelect = document.getElementById("model");

    if (!provider) {
        modelSelect.disabled = true;
        modelSelect.innerHTML = '<option value="">-- Select Model --</option>';
        updateUploadButtonState();
        return;
    }

    try {
        const data = await apiCall(`/api/models/${provider}`);
        modelSelect.innerHTML = '<option value="">-- Select Model --</option>';

        data.models.forEach((model) => {
            const option = document.createElement("option");
            option.value = model;
            option.textContent = model;
            modelSelect.appendChild(option);
        });

        modelSelect.disabled = false;
        hideMessage("validation-msg");
    } catch (error) {
        showMessage("validation-msg", `Error loading models: ${error.message}`, "error");
        modelSelect.disabled = true;
    }

    updateUploadButtonState();
}

/**
 * Update upload button state
 */
function updateUploadButtonState() {
    const provider = document.getElementById("provider").value;
    const model = document.getElementById("model").value;
    const file = document.getElementById("schema-file").files[0];
    const uploadBtn = document.getElementById("upload-btn");

    uploadBtn.disabled = !provider || !model || !file;
}

/**
 * Handle file selection
 */
document.addEventListener("DOMContentLoaded", () => {
    const uploadArea = document.getElementById("upload-area");
    const fileInput = document.getElementById("schema-file");
    const uploadBtn = document.getElementById("upload-btn");
    const fileNameDisplay = document.getElementById("file-name");
    const modelSelect = document.getElementById("model");

    // Upload area click
    uploadArea.addEventListener("click", () => fileInput.click());

    // File input change
    fileInput.addEventListener("change", () => {
        const file = fileInput.files[0];
        if (file) {
            fileNameDisplay.textContent = `Selected: ${file.name}`;
            updateUploadButtonState();
        }
    });

    // Model select change
    modelSelect.addEventListener("change", updateUploadButtonState);

    // Drag and drop
    uploadArea.addEventListener("dragover", (e) => {
        e.preventDefault();
        uploadArea.classList.add("dragover");
    });

    uploadArea.addEventListener("dragleave", () => {
        uploadArea.classList.remove("dragover");
    });

    uploadArea.addEventListener("drop", (e) => {
        e.preventDefault();
        uploadArea.classList.remove("dragover");

        const files = e.dataTransfer.files;
        if (files.length > 0) {
            fileInput.files = files;
            const event = new Event("change", { bubbles: true });
            fileInput.dispatchEvent(event);
        }
    });

    // Upload button
    uploadBtn.addEventListener("click", handleUpload);
});

/**
 * Handle SQL schema upload
 */
async function handleUpload() {
    const fileInput = document.getElementById("schema-file");
    const provider = document.getElementById("provider").value;
    const model = document.getElementById("model").value;
    const uploadBtn = document.getElementById("upload-btn");
    const progressBar = document.getElementById("upload-progress");
    const progressBarFill = document.getElementById("upload-progress-bar");
    const messageDiv = document.getElementById("upload-message");

    if (!fileInput.files[0] || !provider || !model) {
        showMessage("validation-msg", "Please fill all fields", "error");
        return;
    }

    uploadBtn.disabled = true;
    progressBar.classList.remove("hidden");
    progressBarFill.style.width = "0%";
    hideMessage("upload-message");

    try {
        const formData = new FormData();
        formData.append("file", fileInput.files[0]);
        formData.append("provider", provider);
        formData.append("model", model);

        // Simulate progress
        const progressInterval = setInterval(() => {
            const current = parseFloat(progressBarFill.style.width) || 0;
            if (current < 90) {
                progressBarFill.style.width = current + Math.random() * 30 + "%";
            }
        }, 200);

        const response = await fetch("/api/upload-schema", {
            method: "POST",
            body: formData,
        });

        clearInterval(progressInterval);
        progressBarFill.style.width = "100%";

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error);
        }

        const data = await response.json();

        // Display SQL model and templates
        displaySqlModel(data.sql_model);
        displayTemplates(data.templates, data.sql_summary);

        showToast("Schema analyzed successfully!", "success");
        messageDiv.className = "message success";
        messageDiv.textContent = `Found ${data.templates.length} templates`;
        messageDiv.style.display = "block";
    } catch (error) {
        showMessage("upload-message", `Upload failed: ${error.message}`, "error");
        progressBarFill.style.width = "0%";
    } finally {
        uploadBtn.disabled = false;
        setTimeout(() => {
            progressBar.classList.add("hidden");
        }, 1000);
    }
}

/**
 * Display SQL Model with tables and columns
 */
function displaySqlModel(sqlModel) {
    const container = document.getElementById("sql-model-container");
    const sqlModelDiv = document.getElementById("sql-model-details");

    if (!sqlModel || !sqlModel.tables || sqlModel.tables.length === 0) {
        return;
    }

    // Create HTML for tables and columns
    let htmlContent = '<div class="sql-model-content">';

    sqlModel.tables.forEach((table) => {
        htmlContent += `
            <div class="sql-table">
                <div class="sql-table-header">
                    <h4>📊 ${table.name}</h4>
                    <span class="column-count">${table.columns.length} columns</span>
                </div>
                <p class="sql-table-description">${table.description || "No description"}</p>
                <div class="columns-list">
                    <table class="columns-table">
                        <thead>
                            <tr>
                                <th>Column Name</th>
                                <th>Type</th>
                                <th>Description</th>
                            </tr>
                        </thead>
                        <tbody>
        `;

        table.columns.forEach((column) => {
            htmlContent += `
                            <tr>
                                <td class="column-name">${column.name}</td>
                                <td class="column-type">${column.type}</td>
                                <td class="column-desc">${column.description || "-"}</td>
                            </tr>
            `;
        });

        htmlContent += `
                        </tbody>
                    </table>
                </div>
            </div>
        `;
    });

    htmlContent += '</div>';
    sqlModelDiv.innerHTML = htmlContent;
    container.classList.remove("hidden");
}

/**
 * Display template list
 */
function displayTemplates(templates, sqlSummary) {
    const container = document.getElementById("templates-container");
    const templatesList = document.getElementById("templates-list");
    const sqlSummaryDiv = document.getElementById("sql-summary");

    // Update SQL summary
    document.getElementById("table-count").textContent = `📊 Tables: ${sqlSummary.table_count}`;
    document.getElementById("column-count").textContent = `📋 Columns: ${sqlSummary.total_columns}`;

    // Create template cards
    templatesList.innerHTML = "";
    templates.forEach((template) => {
        const card = document.createElement("div");
        card.className = `card template-card ${template.is_mappable ? "mappable" : "unmappable"}`;

        const badge = template.is_mappable
            ? '<span class="badge badge-success">✓ Mappable</span>'
            : '<span class="badge badge-gray">⊘ Not Mappable</span>';

        card.innerHTML = `
            <div class="template-header">
                <h4>${template.template_id}</h4>
                ${badge}
            </div>
            <p class="template-desc">${template.description || "No description"}</p>
            <p class="template-meta">
                <span class="data-points-count">${template.data_points_count} data points</span>
            </p>
            ${
                template.is_mappable
                    ? `<button class="btn btn-primary btn-block" onclick="selectTemplate('${template.template_id}')">View Mappings →</button>`
                    : '<button class="btn btn-outline btn-block" disabled>Not Mappable</button>'
            }
        `;

        templatesList.appendChild(card);
    });

    container.classList.remove("hidden");
}

/**
 * Select a template and navigate to details
 */
function selectTemplate(templateId) {
    window.location.href = `/template-details?id=${templateId}`;
}

// Add CSS for template cards and SQL model
const style = document.createElement("style");
style.textContent = `
    .sql-model-card {
        background-color: #f8f9fa;
        border-left: 4px solid var(--primary-color);
        padding: 1.5rem;
        border-radius: 4px;
        margin-bottom: 2rem;
    }

    .sql-model-card h2 {
        margin-top: 0;
        color: var(--primary-color);
    }

    .sql-model-content {
        display: flex;
        flex-direction: column;
        gap: 1.5rem;
    }

    .sql-table {
        background-color: white;
        border: 1px solid #e0e0e0;
        border-radius: 4px;
        padding: 1.5rem;
        margin-bottom: 0.5rem;
    }

    .sql-table-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.5rem;
    }

    .sql-table-header h4 {
        margin: 0;
        font-size: 1.1rem;
        color: #2c3e50;
    }

    .column-count {
        background-color: var(--light-gray);
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
        color: var(--text-light);
    }

    .sql-table-description {
        color: var(--text-light);
        font-size: 0.9rem;
        margin: 0.5rem 0 1rem;
    }

    .columns-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.9rem;
    }

    .columns-table thead {
        background-color: var(--light-gray);
    }

    .columns-table th {
        padding: 0.75rem;
        text-align: left;
        font-weight: 600;
        color: #2c3e50;
        border-bottom: 2px solid #e0e0e0;
    }

    .columns-table td {
        padding: 0.75rem;
        border-bottom: 1px solid #f0f0f0;
    }

    .columns-table tbody tr:hover {
        background-color: #fafafa;
    }

    .column-name {
        font-family: "Courier New", monospace;
        font-weight: 600;
        color: #2c3e50;
    }

    .column-type {
        font-family: "Courier New", monospace;
        color: #7f8c8d;
        font-size: 0.85rem;
    }

    .column-desc {
        color: var(--text-light);
    }

    .templates-intro {
        color: var(--text-light);
        margin-bottom: 1.5rem;
    }

    .sql-summary {
        background-color: var(--light-gray);
        padding: 1rem;
        border-radius: 4px;
        margin-bottom: 1.5rem;
        display: flex;
        gap: 2rem;
    }

    .sql-summary span {
        font-weight: 500;
    }

    .templates-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
        gap: 1.5rem;
    }

    .template-card {
        cursor: pointer;
        transition: all 0.2s;
    }

    .template-card.unmappable {
        opacity: 0.7;
        cursor: default;
    }

    .template-header {
        display: flex;
        justify-content: space-between;
        align-items: start;
        margin-bottom: 0.5rem;
    }

    .template-header h4 {
        margin: 0;
        font-size: 1.05rem;
        flex: 1;
    }

    .badge {
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.8rem;
        white-space: nowrap;
        font-weight: 600;
    }

    .badge-success {
        background-color: #d4edda;
        color: #155724;
    }

    .badge-gray {
        background-color: var(--light-gray);
        color: var(--text-light);
    }

    .template-desc {
        color: var(--text-light);
        font-size: 0.9rem;
        margin-bottom: 0.75rem;
    }

    .template-meta {
        font-size: 0.85rem;
        color: var(--text-light);
        margin-bottom: 1rem;
    }

    .data-points-count {
        background-color: var(--light-gray);
        padding: 0.25rem 0.5rem;
        border-radius: 2px;
    }

    .btn-block {
        width: 100%;
    }
`;
document.head.appendChild(style);
