const API_BASE = "http://127.0.0.1:9000"; 

// Simulate data (in a real app, fetch from API)
// document.addEventListener("DOMContentLoaded", () => {
//     updateCard("totalRooms", 15);
//     updateCard("totalResidents", 48);
//     updateCard("totalDues", "₹12,300");
//     updateCard("totalPayments", "₹54,800");
//   });
  
  // Update card content by ID
  function updateCard(id, value) {
    const card = document.getElementById(id);
    if (card) {
      card.querySelector("p").textContent = value;
    }
  }
  
  // Navigation button logic
  const routes = {
    residents: "./residents.html",
    rooms: "./rooms.html",
    dues: "./dues.html",
    payments: "./payments.html"
  };
  
  document.querySelectorAll(".nav-btn").forEach(button => {
    button.addEventListener("click", () => {
      const target = button.dataset.route;
      if (routes[target]) {
        window.location.href = routes[target];
      } else {
        alert("Coming soon!");
      }
    });
  });
  
  function goTo(page) {
    window.location.href = page;
  }
  