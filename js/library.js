const API_URL = "http://127.0.0.1:8000/api";

async function apiRequest(path, options = {}) {
    const response = await fetch(`${API_URL}${path}`, {
        credentials: "include",
        headers: {
            "Content-Type": "application/json",
            ...(options.headers || {})
        },
        ...options
    });

    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
        throw new Error(data.error || "The backend request failed.");
    }
    return data;
}

function escapeHtml(value) {
    return String(value ?? "").replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    }[character]));
}

function formatDate(value) {
    if (!value) return "-";
    return new Date(`${value}T00:00:00`).toLocaleDateString(undefined, {
        day: "2-digit",
        month: "short",
        year: "numeric"
    });
}

function initials(value) {
    return String(value || "")
        .split(/\s+/)
        .filter(Boolean)
        .slice(0, 2)
        .map(part => part[0])
        .join("")
        .toUpperCase();
}

function showError(error) {
    console.error(error);
    alert(error.message || "Unable to connect to the backend.");
}

async function loadBooks() {
    const books = await apiRequest("/books/");
    const table = document.querySelector("[data-books-table]");
    if (table) {
        table.innerHTML = `
            <div class="table-head book-table-head"><span>BOOK</span><span>AUTHOR</span><span>CATEGORY</span><span>STATUS</span></div>
            ${books.map(book => `
            <div class="table-row">
                <div class="table-book">
                    <div class="tiny-cover">${escapeHtml(initials(book.title))}</div>
                    <div><strong>${escapeHtml(book.title)}</strong><small>ISBN ${escapeHtml(book.isbn)}</small></div>
                </div>
                <span>${escapeHtml(book.author)}</span>
                <span>${escapeHtml(book.category)}</span>
                <span class="${book.quantity > 0 ? "status-safe" : "status-due"}">
                    ${book.quantity > 0 ? `${book.quantity} Available` : "Out of stock"}
                </span>
            </div>
            `).join("") || "<div class=\"table-row\"><span>No books found.</span></div>"}`;
    }

    const grid = document.querySelector("[data-books-grid]");
    if (grid) {
        grid.innerHTML = books.map(book => `
            <div class="book-card">
                <div class="book-large cover-green">
                    <small>${escapeHtml(book.author)}</small>
                    <strong>${escapeHtml(book.title)}</strong>
                </div>
                <h3>${escapeHtml(book.title)}</h3>
                <p>${escapeHtml(book.author)}</p>
                <span class="${book.quantity > 0 ? "available" : "not-available"}">
                    ● ${book.quantity > 0 ? `${book.quantity} available` : "Out of stock"}
                </span>
                ${book.quantity > 0 ? `<button class="primary-btn" data-issue-book="${book.id}">Borrow book</button>` : ""}
            </div>
        `).join("") || "<p>No books found.</p>";
    }
}

async function loadStats() {
    const stats = await apiRequest("/books/stats/");
    const values = document.querySelectorAll("[data-stat]");
    values.forEach(element => {
        const key = element.dataset.stat;
        if (key in stats) element.textContent = stats[key];
    });
}

async function loadStudents() {
    const students = await apiRequest("/students/");
    const table = document.querySelector("[data-students-table]");
    if (!table) return;
    table.innerHTML = `
        <div class="table-head students-head"><span>STUDENT</span><span>DEPARTMENT</span><span>BOOKS</span><span>STATUS</span></div>
        ${students.map(student => `
        <div class="table-row">
            <div class="table-book">
                <div class="student-avatar">${escapeHtml(initials(student.name))}</div>
                <div><strong>${escapeHtml(student.name)}</strong><small>${escapeHtml(student.email || "No email")}</small></div>
            </div>
            <span>Student</span>
            <span>${student.issued_books}</span>
            <span class="status-safe">Active</span>
        </div>
        `).join("") || "<div class=\"table-row\"><span>No students found.</span></div>"}`;
}

function issuedStatus(record) {
    if (record.status === "returned") return ["status-safe", "Returned"];
    const overdue = new Date(`${record.due_date}T23:59:59`) < new Date();
    return overdue ? ["status-due", "Overdue"] : ["status-safe", "On Time"];
}

async function loadIssuedBooks() {
    const records = await apiRequest("/transactions/issued/");
    const table = document.querySelector("[data-issued-table]");
    if (!table) return;

    const active = records.filter(record => record.status === "issued");
    const overdue = active.filter(record => new Date(`${record.due_date}T23:59:59`) < new Date());
    const totalIssued = document.querySelector("[data-issued-count]");
    const overdueCount = document.querySelector("[data-overdue-count]");
    const onTimeCount = document.querySelector("[data-ontime-count]");
    if (totalIssued) totalIssued.textContent = active.length;
    if (overdueCount) overdueCount.textContent = overdue.length;
    if (onTimeCount) onTimeCount.textContent = active.length - overdue.length;

    table.innerHTML = `
        <div class="table-head"><span>BOOK</span><span>STUDENT</span><span>DUE DATE</span><span>STATUS</span></div>
        ${records.map(record => {
        const [statusClass, statusText] = issuedStatus(record);
        return `
            <div class="table-row">
                <div class="table-book">
                    <div class="tiny-cover">${escapeHtml(initials(record.book))}</div>
                    <div><strong>${escapeHtml(record.book)}</strong><small>${escapeHtml(record.student)}</small></div>
                </div>
                <span>${escapeHtml(record.student)}</span>
                <span>${formatDate(record.due_date)}</span>
                <span class="${statusClass}">${statusText}</span>
                ${record.status === "issued" ? `<button class="primary-btn" data-return-book="${record.id}">Return</button>` : ""}
            </div>
        `;
        }).join("") || "<div class=\"table-row\"><span>No issued books found.</span></div>"}`;
}

async function loadMyBooks() {
    const records = await apiRequest("/transactions/my-books/");
    const table = document.querySelector("[data-my-books-table]");
    if (!table) return;
    table.innerHTML = `
        <div class="table-head"><span>BOOK</span><span>ISSUED DATE</span><span>DUE DATE</span><span>STATUS</span></div>
        ${records.map(record => {
        const [statusClass, statusText] = issuedStatus(record);
        return `
            <div class="table-row">
                <div class="table-book">
                    <div class="tiny-cover">${escapeHtml(initials(record.book))}</div>
                    <div><strong>${escapeHtml(record.book)}</strong><small>${escapeHtml(record.author)}</small></div>
                </div>
                <span>${formatDate(record.issue_date)}</span>
                <span>${formatDate(record.due_date)}</span>
                <span class="${statusClass}">${statusText}</span>
                ${record.status === "issued" ? `<button class="primary-btn" data-return-book="${record.id}">Return</button>` : ""}
            </div>
        `;
        }).join("") || "<div class=\"table-row\"><span>No books issued to you.</span></div>"}`;
}

async function loadDashboardBooks() {
    const container = document.querySelector("[data-dashboard-books]");
    if (!container) return;
    const records = (await apiRequest("/transactions/my-books/"))
        .filter(record => record.status === "issued")
        .slice(0, 3);
    container.innerHTML = records.map(record => `
        <div class="issued-row">
            <div class="small-book">${escapeHtml(initials(record.book))}</div>
            <div><h3>${escapeHtml(record.book)}</h3><p>${escapeHtml(record.author)}</p></div>
            <span class="due">Due ${formatDate(record.due_date)}</span>
        </div>
    `).join("") || "<p>No books currently issued.</p>";
}

async function loadCurrentUser() {
    const user = await apiRequest("/me/");
    localStorage.setItem("libraryUser", JSON.stringify(user));
    document.querySelectorAll("[data-user-name]").forEach(element => element.textContent = user.name);
    document.querySelectorAll("[data-user-email]").forEach(element => element.textContent = user.email || "No email");
    document.querySelectorAll("[data-user-initials]").forEach(element => element.textContent = initials(user.name));
    return user;
}

async function issueBook(bookId) {
    const user = await loadCurrentUser();
    const issueDate = new Date();
    const dueDate = new Date(issueDate);
    dueDate.setDate(dueDate.getDate() + 14);
    const toIsoDate = date => date.toISOString().slice(0, 10);
    await apiRequest("/transactions/issue/", {
        method: "POST",
        body: JSON.stringify({
            user_id: user.id,
            book_id: bookId,
            issue_date: toIsoDate(issueDate),
            due_date: toIsoDate(dueDate)
        })
    });
    alert("Book issued successfully.");
    await loadBooks();
}

async function returnBook(transactionId) {
    await apiRequest(`/transactions/return/${transactionId}/`, { method: "POST" });
    alert("Book returned successfully.");
    await Promise.all([loadIssuedBooks(), loadMyBooks(), loadBooks(), loadStats()]);
}

function bindSearch(inputSelector, itemSelector) {
    const input = document.querySelector(inputSelector);
    if (!input) return;
    input.addEventListener("input", () => {
        const term = input.value.toLowerCase();
        document.querySelectorAll(itemSelector).forEach(item => {
            item.hidden = !item.textContent.toLowerCase().includes(term);
        });
    });
}

function bindLogout() {
    document.querySelectorAll('a[href*="logout.php"]').forEach(link => {
        link.addEventListener("click", async event => {
            event.preventDefault();
            try {
                await apiRequest("/logout/", { method: "POST" });
            } finally {
                localStorage.removeItem("libraryUser");
                window.location.href = "login.html";
            }
        });
    });
}

document.addEventListener("click", event => {
    const issueButton = event.target.closest("[data-issue-book]");
    const returnButton = event.target.closest("[data-return-book]");
    if (issueButton) issueBook(issueButton.dataset.issueBook).catch(showError);
    if (returnButton) returnBook(returnButton.dataset.returnBook).catch(showError);
});

document.addEventListener("DOMContentLoaded", async () => {
    bindLogout();
    if (!document.querySelector(".dashboard")) return;
    try {
        await loadCurrentUser();
        await Promise.all([
            loadBooks(),
            loadStats(),
            loadStudents(),
            loadIssuedBooks(),
            loadMyBooks(),
            loadDashboardBooks()
        ]);
        bindSearch(".search-box input", "[data-books-table] .table-row, [data-students-table] .table-row, [data-books-grid] .book-card");
    } catch (error) {
        if (!window.location.pathname.endsWith("login.html")) showError(error);
    }
});
