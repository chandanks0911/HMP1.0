const API_BASE = "http://localhost:9000/residents";
const token = sessionStorage.getItem("token");

document.addEventListener("DOMContentLoaded", () => {
    loadResidents();

    const form = document.getElementById("addResidentForm");
    form.addEventListener("submit", async (e) => {
        e.preventDefault();

        const formData = {
            name: form.name.value,
            age: parseInt(form.age.value),
            gender: form.gender.value,
            phone: form.phone.value,
            room_no: form.room_no.value,
            aadhar: form.aadhar.value
        };
            
        const response = await fetch(`${API_BASE}/add`, {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            Authorization: token,
            body: JSON.stringify(formData)
        });

        if (response.ok) {
            alert("Resident added successfully!");
            form.reset();
            loadResidents();
        } else {
            const err = await response.json();
            alert("Failed to add resident: " + err.detail);
        }
    });

    document.getElementById("searchBtn").addEventListener("click", async () => {
        const rui = document.getElementById("searchInput").value.trim();
        if (!rui) return alert("Please enter RUI to search");

        const response = await fetch(`${API_BASE}/search?rui=${rui}`);
        if (response.ok) {
            const resident = await response.json();
            renderResidents([resident]);
        } else {
            alert("Resident not found!");
        }
    });
});

async function loadResidents() {
    const res = await fetch(`${API_BASE}/`,{
    method: "GET",
    headers: {"Content-Type": "application/json"},
    "Authorization": token
  });
    if (res.ok) {
        const data = await res.json();
        renderResidents(data);
    } else {
        console.error("Failed to load residents");
    }
}

function renderResidents(residents) {
    const tableBody = document.querySelector("#residentTable tbody");
    tableBody.innerHTML = "";

    residents.forEach(resident => {
        const row = document.createElement("tr");
        row.innerHTML = `
            <td>${resident.name}</td>
            <td>${resident.age}</td>
            <td>${resident.gender}</td>
            <td>${resident.phone}</td>
            <td>${resident.room_no}</td>
            <td>${resident.rui}</td>
            <td>
                <button onclick="editResident('${resident.rui}')">Edit</button>
                <button onclick="deleteResident('${resident.rui}')">Delete</button>
            </td>
        `;
        tableBody.appendChild(row);
    });
}

async function deleteResident(rui) {
    if (!confirm("Are you sure you want to delete this resident?")) return;

    const res = await fetch(`${API_BASE}/delete/${rui}`, {
        method: "DELETE",
        headers: {
            "Content-Type": "application/json",
            "Authorization": token
        }
    });

    if (res.ok) {
        alert("Resident deleted");
        loadResidents();
    } else {
        const err = await res.json();
        alert("Failed to delete: " + err.detail);
    }
}

async function editResident(rui) {
    const currentName = prompt("Enter new name:");
    const currentAge = prompt("Enter new age:");
    const currentPhone = prompt("Enter new phone number:");

    if (!currentName || !currentAge || !currentPhone) {
        alert("All fields are required to update.");
        return;
    }

    const response = await fetch(`${API_BASE}/edit/${rui}`, {
        method: "PUT",
        headers: {"Content-Type": "application/json"},
        Authorization: token,
        body: JSON.stringify({
            name: currentName,
            age: parseInt(currentAge),
            phone: currentPhone
        })
    });

    if (response.ok) {
        alert("Resident updated");
        loadResidents();
    } else {
        const err = await response.json();
        alert("Failed to update: " + err.detail);
    }
}
