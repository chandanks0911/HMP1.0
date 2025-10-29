document.addEventListener("DOMContentLoaded", function () {
    const form = document.getElementById("auth-form");
    const formTitle = document.getElementById("form-title");
    const registerFields = document.getElementById("register-fields");
    const confirmPassField = document.getElementById("confirm-pass-field");
    const toggleForm = document.getElementById("toggle-form");
    const messageBox = document.getElementById("message-box");
  
    let isRegistering = false; // Default to LOGIN
  
    // Initialize view to login
    function setView() {
      if (isRegistering) {
        formTitle.innerText = "Register";
        registerFields.style.display = "block";
        confirmPassField.style.display = "block";
        toggleForm.innerHTML = `Already have an account? <a href="#">Login</a>`;
      } else {
        formTitle.innerText = "Login";
        registerFields.style.display = "none";
        confirmPassField.style.display = "none";
        toggleForm.innerHTML = `Don't have an account? <a href="#">Register</a>`;
      }
      messageBox.innerText = "";
    }
  
    setView(); // Set initial view
  
    toggleForm.addEventListener("click", function (event) {
      event.preventDefault();
      isRegistering = !isRegistering;
      setView();
    });
  
    form.addEventListener("submit", async function (event) {
      event.preventDefault();
  
      const phone = document.getElementById("phone").value;
      const password = document.getElementById("password").value;
      const hostelName = document.getElementById("hostel_name")?.value;
      const confirmPassword = document.getElementById("confirm_password")?.value;
  
      const url = isRegistering
        ? "http://127.0.0.1:9000/register"
        : "http://127.0.0.1:9000/login";
  
      let payload = { phone, password };
  
      if (isRegistering) {
        if (!hostelName || !confirmPassword) {
          showMessage("All fields are required for registration.", true);
          return;
        }
        if (password !== confirmPassword) {
          showMessage("Passwords do not match!", true);
          return;
        }
        payload.hostel_name = hostelName;
      }
  
      try {
        const response = await fetch(url, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
  
        const data = await response.json();
  
        if (response.ok) {
          showMessage(data.message || "Success!", false);
  
          if (isRegistering) {
            formTitle.innerText = "Registration Successful! Redirecting...";
            setTimeout(() => toggleForm.click(), 2000);
          } else {
            sessionStorage.setItem("token", `Bearer ${data.token}`);
            showMessage("Login successful! Redirecting...", false);
            setTimeout(() => {
              window.location.href = "dashboard.html";
            }, 1500);
          }
        } else {
          showMessage(data.error || "Something went wrong!", true);
        }
      } catch (error) {
        console.error("Error:", error);
        showMessage("Server error. Please try again later.", true);
      }
    });
  
    function showMessage(message, isError = false) {
      messageBox.innerText = message;
      messageBox.style.color = isError ? "red" : "green";
      messageBox.style.marginTop = "10px";
    }
  });
  