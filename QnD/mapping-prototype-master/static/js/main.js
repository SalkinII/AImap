/**
 * Utility function to make API calls with timeout
 * Default timeout: 15 minutes (900 seconds) for prototype with multiple LLM calls
 */
async function apiCall(url, method = "GET", data = null, timeout = 900000) {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), timeout);

    const options = {
        method,
        headers: {
            "Content-Type": "application/json",
        },
        signal: controller.signal,
    };

    if (data && method !== "GET") {
        options.body = JSON.stringify(data);
    }

    try {
        const response = await fetch(url, options);

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || "An error occurred");
        }

        return response.json();
    } catch (error) {
        // Handle abort errors (timeout)
        if (error.name === "AbortError") {
            throw new Error(`Request timeout after ${timeout / 1000} seconds`);
        }
        // Re-throw other errors
        throw error;
    } finally {
        clearTimeout(timeoutId);
    }
}

/**
 * Show toast notification
 */
function showToast(message, type = "info", duration = 3000) {
    const toast = document.getElementById("toast");
    if (!toast) return;

    toast.textContent = message;
    toast.className = `toast ${type}`;
    toast.classList.remove("hidden");

    setTimeout(() => {
        toast.classList.add("hidden");
    }, duration);
}

/**
 * Show message in validation/info area
 */
function showMessage(elementId, message, type = "info") {
    const element = document.getElementById(elementId);
    if (!element) return;

    element.textContent = message;
    element.className = `message ${type}`;
    element.style.display = "block";
}

/**
 * Hide message
 */
function hideMessage(elementId) {
    const element = document.getElementById(elementId);
    if (!element) return;
    element.style.display = "none";
}

/**
 * Copy text to clipboard
 */
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        showToast("Copied to clipboard!", "success");
    });
}

/**
 * Format JSON for display
 */
function formatJson(obj) {
    return JSON.stringify(obj, null, 2);
}
