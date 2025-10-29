// scripts/dues.js

const API_BASE = "http://127.0.0.1:9000"; 

document.addEventListener("DOMContentLoaded", () => {
    const duesTableBody = document.querySelector("#duesTable tbody");
    const searchInput = document.getElementById("searchInput");
    const searchButton = document.getElementById("searchButton");
  
    // Load all dues on page load
    fetchDues();
  
    // Search handler
    searchButton.addEventListener("click", () => {
      const rui = searchInput.value.trim();
      if (rui) {
        fetch(`/residents/search?rui=${rui}`)
          .then((res) => res.json())
          .then((data) => {
            if (data && data.rui) {
              fetch(`/dues/${data.rui}`)
                .then((res) => res.json())
                .then((due) => renderDues([due]))
                .catch((err) => console.error("Failed to fetch dues:", err));
            } else {
              duesTableBody.innerHTML = "<tr><td colspan='5'>No resident found</td></tr>";
            }
          });
      } else {
        fetchDues();
      }
    });
  
    function fetchDues() {
      fetch("/dues/")
        .then((res) => res.json())
        .then((data) => renderDues(data))
        .catch((err) => console.error("Failed to fetch dues:", err));
    }
  
    function renderDues(duesList) {
      duesTableBody.innerHTML = "";
      if (!duesList.length) {
        duesTableBody.innerHTML = "<tr><td colspan='5'>No dues found</td></tr>";
        return;
      }
  
      duesList.forEach((due) => {
        const tr = document.createElement("tr");
        tr.innerHTML = `
          <td>${due.rui}</td>
          <td>${due.due_amount}</td>
          <td>${due.last_paid_date || "N/A"}</td>
          <td>${due.updated_at}</td>
          <td><button class="action-button pay-btn" onclick="markAsPaid('${due.rui}')">Mark Paid</button></td>
        `;
        duesTableBody.appendChild(tr);
      });
    }
  });
  
  function markAsPaid(rui) {
    if (!confirm("Are you sure you want to mark this due as paid?")) return;
  
    fetch(`/payments/add`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ rui: rui, amount_paid: 1000 }) // Replace 1000 with actual due amount if needed
    })
      .then((res) => {
        if (!res.ok) throw new Error("Failed to update payment");
        return res.json();
      })
      .then(() => {
        alert("Payment recorded successfully");
        window.location.reload();
      })
      .catch((err) => alert("Error: " + err.message));
  }  