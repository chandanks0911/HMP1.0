// scripts/payments.js

document.addEventListener("DOMContentLoaded", () => {
    const paymentsTableBody = document.querySelector("#paymentsTable tbody");
    const searchInput = document.getElementById("searchInput");
    const searchButton = document.getElementById("searchButton");
  
    // Load all payments on page load
    fetchPayments();
  
    // Search handler
    searchButton.addEventListener("click", () => {
      const rui = searchInput.value.trim();
      if (rui) {
        fetch(`/payments/resident/${rui}`)
          .then((res) => res.json())
          .then((data) => renderPayments(data))
          .catch((err) => {
            console.error("Failed to fetch resident payments:", err);
            paymentsTableBody.innerHTML = "<tr><td colspan='4'>No records found</td></tr>";
          });
      } else {
        fetchPayments();
      }
    });
  
    function fetchPayments() {
      fetch("/payments/all?page=1&page_size=100")
        .then((res) => res.json())
        .then((data) => renderPayments(data.payments))
        .catch((err) => {
          console.error("Failed to fetch payments:", err);
          paymentsTableBody.innerHTML = "<tr><td colspan='4'>No payments found</td></tr>";
        });
    }
  
    function renderPayments(payments) {
      paymentsTableBody.innerHTML = "";
      if (!payments.length) {
        paymentsTableBody.innerHTML = "<tr><td colspan='4'>No payments found</td></tr>";
        return;
      }
  
      payments.forEach((payment) => {
        const tr = document.createElement("tr");
        tr.innerHTML = `
          <td>${payment.rui}</td>
          <td>${payment.amount_paid}</td>
          <td>${payment.payment_date}</td>
          <td><button class="action-button view-btn" onclick="viewPayment('${payment.rui}')">View</button></td>
        `;
        paymentsTableBody.appendChild(tr);
      });
    }
  });
  
  function viewPayment(rui) {
    window.location.href = `/resident.html?rui=${encodeURIComponent(rui)}`;
  }