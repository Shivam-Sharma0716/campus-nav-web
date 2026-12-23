async function findRoute() {
  const source = document.getElementById("source").value;
  const destination = document.getElementById("destination").value;
  const box = document.getElementById("route-result");
  box.textContent = "Calculating...";

  const res = await fetch("/api/navigate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ source, destination })
  });
  const data = await res.json();
  if (!res.ok) {
    box.textContent = data.error || "Error";
    return;
  }
  box.innerHTML = `<strong>${data.formatted}</strong>`;
}

async function undoRoute() {
  const box = document.getElementById("undo-result");
  const res = await fetch("/api/undo", { method: "POST" });
  const data = await res.json();
  if (!res.ok) {
    box.textContent = data.error || "Error";
    return;
  }
  box.textContent = `${data.message} (Current location: ${data.current_location})`;
}

async function getBookings() {
  const date = document.getElementById("booking-date").value;
  const box = document.getElementById("booking-result");
  box.textContent = "Loading...";

  const res = await fetch(`/api/bookings/day?date=${encodeURIComponent(date)}`);
  const data = await res.json();
  if (!res.ok) {
    box.textContent = data.error || "Error";
    return;
  }
  if (data.bookings.length === 0) {
    box.textContent = "No bookings found for this date.";
    return;
  }
  box.innerHTML = data.bookings
    .slice(0, 5)
    .map(b => `<div>${b.id} | ${b.room} | ${b.title} (${b.time})</div>`)
    .join("");
}

async function peekService() {
  const box = document.getElementById("service-result");
  const res = await fetch("/api/services/next");
  const data = await res.json();
  if (!res.ok) {
    box.textContent = data.error || "Error";
    return;
  }
  box.textContent = `Next: ${data.id} | ${data.name} | ${data.type} | Priority ${data.priority}`;
}

async function serveService() {
  const box = document.getElementById("service-result");
  const res = await fetch("/api/services/serve", { method: "POST" });
  const data = await res.json();
  if (!res.ok) {
    box.textContent = data.error || "Error";
    return;
  }
  box.textContent = data.message;
}