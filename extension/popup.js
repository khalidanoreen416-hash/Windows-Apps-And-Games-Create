const toggle = document.getElementById("toggleCatch");
const statusText = document.getElementById("appStatus");

chrome.storage.local.get("autoCatch", (data) => {
  toggle.checked = data.autoCatch !== false;
});

toggle.addEventListener("change", () => {
  chrome.storage.local.set({ autoCatch: toggle.checked });
});

fetch("http://localhost:45678/ping")
  .then(() => {
    statusText.textContent = "● Connected to PC App";
    statusText.style.color = "#059669";
  })
  .catch(() => {
    statusText.textContent = "● PC App Not Running (Open App First)";
    statusText.style.color = "#DC2626";
  });
