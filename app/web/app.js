const form = document.querySelector("#chat-form");
const input = document.querySelector("#employee-id");
const messages = document.querySelector("#messages");
const suggestions = document.querySelector("#suggestions");

function addMessage(text, kind, result) {
  const row = document.createElement("div");
  row.className = `message-row ${kind}-row`;
  const avatar = kind === "assistant" ? '<div class="message-avatar">A</div>' : "";
  const data = result?.success
    ? `<dl class="result-data"><div><dt>Employee</dt><dd>${result.employee_id}</dd></div><div><dt>Username</dt><dd>${result.username}</dd></div><div><dt>Email</dt><dd>${result.email}</dd></div><div class="password"></div></dl>`
    : "";
  row.innerHTML = `${avatar}<div class="message ${kind}-message"><p>${text}</p>${data}<time>Just now</time></div>`;
  messages.appendChild(row);
  messages.scrollTop = messages.scrollHeight;
}

function explain(result) {
  if (result.success) return `Password reset complete for ${result.username}. Shared the temporary password to your email.`;
  const reasons = {
    USER_NOT_FOUND: "I could not find an employee with that ID. Check the ID and try again.",
    USER_NOT_ACTIVE: "This account is inactive, so its password cannot be reset.",
    SAP_UNAVAILABLE: "The SAP service is unavailable right now. Please try again shortly.",
    SAP_RESET_FAILED: result.detail || "SAP could not complete the reset.",
  };
  return reasons[result.reason] || "I could not complete that request. Please try again.";
}

async function submitEmployeeId(employeeId) {
  addMessage(employeeId, "user");
  suggestions.hidden = true;
  input.value = "";
  input.disabled = true;
  try {
    const response = await fetch("/api/chat", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ employee_id: employeeId }) });
    const result = await response.json();
    addMessage(response.ok ? explain(result) : (result.detail || "The request could not be processed."), "assistant", response.ok ? result : null);
  } catch (error) {
    addMessage("I could not reach the access service. Check that the local server is running and try again.", "assistant");
  } finally {
    input.disabled = false;
    input.focus();
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const employeeId = input.value.trim();
  if (employeeId) submitEmployeeId(employeeId);
});
suggestions.addEventListener("click", (event) => {
  if (event.target.dataset.id) submitEmployeeId(event.target.dataset.id);
});
