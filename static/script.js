const btn = document.getElementById("checkBtn");
const resultBox = document.getElementById("result");

btn.addEventListener("click", async () => {
  const code = document.getElementById("code").value;

  btn.textContent = "Checking...";
  btn.disabled = true;

  try {
    const res = await fetch("/check", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code })
    });
    const data = await res.json();
    showResult(data);
  } catch (err) {
    resultBox.className = "error";
    resultBox.textContent = "Could not connect to the server.";
  }

  btn.textContent = "Check Code";
  btn.disabled = false;
});

function showResult(data) {
  resultBox.classList.remove("hidden", "ok", "error", "warn");

  if (data.status === "ok") {
    resultBox.classList.add("ok");
    resultBox.innerHTML = `
      <h3>✅ Your code is correct!</h3>
      <b>Output:</b><pre>${escapeHtml(data.output) || "(no output)"}</pre>`;
  } else if (data.status === "empty") {
    resultBox.classList.add("warn");
    resultBox.innerHTML = `<h3>⚠️ ${data.message}</h3>`;
  } else {
    resultBox.classList.add("error");
    resultBox.innerHTML = `
      <h3>❌ ${data.type} found</h3>
      <p><b>Line:</b> ${data.line ?? "unknown"}</p>
      <p><b>Message:</b> ${escapeHtml(data.message)}</p>
      <p><b>💡 Solution:</b> ${data.solution}</p>`;
  }
}

// User ke code se HTML inject hone se bachane ke liye
function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}