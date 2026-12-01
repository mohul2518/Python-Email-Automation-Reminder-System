
const API_URL = "";

// API REQUEST
async function apiRequest(endpoint, options = {}) {
    const response = await fetch(`${API_URL}${endpoint}`, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            ...(options.headers || {})
        }
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.detail || "Something went wrong");
    }

    return data;
}

// SAFE HTML
function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[character]);
}

// NAVIGATION
function showPage(pageId, link) {
    document.querySelectorAll(".page").forEach(page => {
        page.classList.add("hidden");
    });

    document.getElementById(pageId).classList.remove("hidden");

    document.querySelectorAll("nav a").forEach(item => {
        item.classList.remove("active");
    });

    if (link) link.classList.add("active");

    const titles = {
        dashboard: "Dashboard",
        contacts: "Contacts",
        reminders: "Reminders",
        logs: "Email Logs"
    };

    document.getElementById("page-title").textContent = titles[pageId];

    if (pageId === "dashboard") loadDashboard();
    if (pageId === "contacts") loadContacts();
    if (pageId === "reminders") loadReminders();
    if (pageId === "logs") loadLogs();
}

// DASHBOARD STATISTICS
async function loadDashboard() {
    const status = document.getElementById("connection-status");

    try {
        const data = await apiRequest("/dashboard/stats");

        document.getElementById("total-contacts").textContent =
            data.total_contacts ?? 0;

        document.getElementById("total-reminders").textContent =
            data.total_reminders ?? 0;

        document.getElementById("pending-reminders").textContent =
            data.pending_reminders ?? 0;

        document.getElementById("sent-reminders").textContent =
            data.sent_reminders ?? 0;

        status.textContent = "Connected successfully to FastAPI backend.";
        status.style.color = "green";

    } catch (error) {
        status.textContent = "Backend connection failed: " + error.message;
        status.style.color = "red";
    }
}

// TABLE DISPLAY
function displayTable(containerId, columns, rows) {
    const container = document.getElementById(containerId);

    if (!rows.length) {
        container.innerHTML = "<p>No records found.</p>";
        return;
    }

    let html = "<table><thead><tr>";

    columns.forEach(column => {
        html += `<th>${escapeHTML(column.label)}</th>`;
    });

    html += "</tr></thead><tbody>";

    rows.forEach(row => {
        html += "<tr>";

        columns.forEach(column => {
            html += `<td>${escapeHTML(row[column.key])}</td>`;
        });

        html += "</tr>";
    });

    html += "</tbody></table>";

    container.innerHTML = html;
}

// LOAD CONTACTS
async function loadContacts() {
    const container = document.getElementById("contacts-table");

    try {
        const rows = await apiRequest("/contacts");

        displayTable("contacts-table", [
            { key: "contact_id", label: "Contact ID" },
            { key: "name", label: "Name" },
            { key: "email", label: "Email" },
            { key: "timezone", label: "Timezone" }
        ], rows);

    } catch (error) {
        container.textContent = "Unable to load contacts: " + error.message;
    }
}

// ADD CONTACT
document.getElementById("contact-form").addEventListener("submit", async function(event) {
    event.preventDefault();

    const message = document.getElementById("contact-message");

    const contact = {
        contact_id: Number(document.getElementById("contact-id").value),
        name: document.getElementById("contact-name").value.trim(),
        email: document.getElementById("contact-email").value.trim(),
        timezone: document.getElementById("contact-timezone").value.trim()
    };

    try {
        await apiRequest("/contacts", {
            method: "POST",
            body: JSON.stringify(contact)
        });

        message.textContent = "Contact added successfully!";
        message.style.color = "green";

        this.reset();

        document.getElementById("contact-timezone").value = "Asia/Kolkata";

        await loadContacts();
        await loadDashboard();

    } catch (error) {
        message.textContent = error.message;
        message.style.color = "red";
    }
});

// LOAD REMINDERS WITH SEND BUTTON
async function loadReminders() {
    const container = document.getElementById("reminders-table");

    try {
        const rows = await apiRequest("/reminders");

        if (!rows.length) {
            container.innerHTML = "<p>No reminders found.</p>";
            return;
        }

        let html = `
            <table>
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Contact ID</th>
                        <th>Title</th>
                        <th>Scheduled At</th>
                        <th>Status</th>
                        <th>Action</th>
                    </tr>
                </thead>
                <tbody>
        `;

        rows.forEach(reminder => {
            const id = Number(reminder.reminder_id);

            html += `
                <tr>
                    <td>${escapeHTML(reminder.reminder_id)}</td>
                    <td>${escapeHTML(reminder.contact_id)}</td>
                    <td>${escapeHTML(reminder.title)}</td>
                    <td>${escapeHTML(reminder.scheduled_at)}</td>
                    <td>${escapeHTML(reminder.status)}</td>
                    <td>
                        ${
                            reminder.status === "PENDING" && Number.isInteger(id)
                            ? `<button onclick="sendReminder(${id})">Send Email</button>`
                            : "Processed"
                        }
                    </td>
                </tr>
            `;
        });

        html += "</tbody></table>";

        container.innerHTML = html;

    } catch (error) {
        container.textContent = "Unable to load reminders: " + error.message;
    }
}

// CREATE REMINDER
document.getElementById("reminder-form").addEventListener("submit", async function(event) {
    event.preventDefault();

    const message = document.getElementById("reminder-message");

    const scheduledAt = document.getElementById("reminder-date").value;

    const reminder = {
        reminder_id: Number(document.getElementById("reminder-id").value),
        contact_id: Number(document.getElementById("reminder-contact").value),
        title: document.getElementById("reminder-title").value.trim(),
        scheduled_at: scheduledAt.replace("T", " ") + ":00",
        template_name: document.getElementById("reminder-template").value
    };

    try {
        await apiRequest("/reminders", {
            method: "POST",
            body: JSON.stringify(reminder)
        });

        message.textContent = "Reminder created successfully!";
        message.style.color = "green";

        this.reset();

        await loadReminders();
        await loadDashboard();

    } catch (error) {
        message.textContent = error.message;
        message.style.color = "red";
    }
});

// SEND EMAIL
async function sendReminder(reminderId) {
    if (!confirm("Do you want to process this reminder?")) {
        return;
    }

    try {
        const result = await apiRequest(
            `/reminders/${reminderId}/send`,
            { method: "POST" }
        );

        alert(result.message + "\nStatus: " + result.status);

        await loadReminders();
        await loadDashboard();
        await loadLogs();

    } catch (error) {
        alert("Error: " + error.message);
    }
}

// EMAIL LOGS
async function loadLogs() {
    const container = document.getElementById("logs-table");

    try {
        const rows = await apiRequest("/email-logs");

        displayTable("logs-table", [
            { key: "id", label: "Log ID" },
            { key: "recipient", label: "Recipient" },
            { key: "subject", label: "Subject" },
            { key: "status", label: "Status" },
            { key: "sent_at", label: "Date" }
        ], rows);

    } catch (error) {
        container.textContent = "Unable to load logs: " + error.message;
    }
}

// INITIAL LOAD
document.addEventListener("DOMContentLoaded", function() {
    loadDashboard();
});
