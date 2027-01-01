const form = document.querySelector(".enquiry form");
const button = form.querySelector("button");
const status = document.getElementById("enquiry-status");

form.onsubmit = async (event) => {
  event.preventDefault();
  if (button.disabled) return;
  const fields = new FormData(form);
  if (!fields.get("cf-turnstile-response")) {
    status.textContent = "Please complete the security check. If it does not load, email us directly.";
    return;
  }
  button.disabled = true;
  status.textContent = "Sending your enquiry…";

  let response;
  try {
    response = await fetch(form.action, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(Object.fromEntries(fields)),
      signal: AbortSignal.timeout(40000),
    });
  } catch {
    status.textContent = "We couldn’t confirm your enquiry was sent. Check your connection or email us directly.";
    return;
  } finally {
    button.disabled = false;
    if (response?.status !== 204) window.turnstile?.reset();
  }

  if (response.status === 204) {
    status.textContent = "Thank you. Your enquiry has been sent.";
    form.hidden = true;
    status.focus();
    return;
  }

  if (response.status === 403) {
    status.textContent = "The security check failed. Please try again or email us directly.";
  } else if (response.status === 429) {
    status.textContent = "Please wait a minute before trying again.";
  } else if (response.status === 400) {
    status.textContent = "Check your email address and event details and try again.";
  } else {
    status.textContent = "We couldn’t send your enquiry. Try again later or email us directly.";
  }
};
form.hidden = false;
