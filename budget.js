const API_URL = "http://127.0.0.1:5000"; // backend server address
let transactions = [];

// Budget Functions
function addTransaction() {
    const categoryInput = document.getElementById('category');
    const amountInput = document.getElementById('amount');

    const category = categoryInput.value.trim();
    const amount = parseFloat(amountInput.value);

    if (!category || isNaN(amount) || amount <= 0) {
        alert('Please enter a valid category and amount!');
        return;
    }

    // Add transaction with enhanced details
    transactions.push({
        id: Date.now(),
        category: category,
        amount: amount,
        date: new Date().toLocaleDateString('en-IN'),
        timestamp: new Date()
    });
    updateTransactionList();
    generateSummary();

    categoryInput.value = "";
    amountInput.value = "";
}

function updateTransactionList() {
    const list = document.getElementById("transactions-list");
    list.innerHTML = transactions.map(t => `<div>${t.category}: ₹${t.amount} on ${t.date}</div>`).join("");
}

async function generateSummary() {
    try {
        const response = await fetch(`${API_URL}/budget`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ transactions })
        });

        const data = await response.json();
        const summary = data.summary;

        document.getElementById("summary-box").innerHTML = `
            <p><b>Total Spent:</b> ₹${summary.total_spent}</p>
            <p><b>Category Breakdown:</b></p>
            <ul>
                ${Object.entries(summary.category_breakdown)
                    .map(([cat, amt]) => `<li>${cat}: ₹${amt}</li>`).join("")}
            </ul>
            <p><b>Insights:</b></p>
            <ul>${summary.insights.map(i => `<li>${i}</li>`).join("") || "<li>No insights.</li>"}</ul>
        `;
    } catch (err) {
        document.getElementById("summary-box").innerHTML = `<p>⚠️ Cannot generate summary (server not running).</p>`;
    }
}
