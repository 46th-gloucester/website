const form = document.querySelector(".enquiry form");
const button = form.querySelector("button");
const status = document.getElementById("enquiry-status");

form.onsubmit = async (event) => {
  event.preventDefault();
  if (button.disabled) return;
  const body = JSON.stringify(Object.fromEntries(new FormData(form)));
  button.disabled = true;
  status.textContent = "Sending your enquiry…";

  let response;
  try {
    response = await fetch(form.action, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body,
      signal: AbortSignal.timeout(30000),
    });
  } catch {
    status.textContent = "We couldn’t confirm your enquiry was sent. Check your connection or email us directly.";
    button.disabled = false;
    return;
  }

  if (response.status === 204) {
    status.textContent = "Thank you. Your enquiry has been sent.";
    form.hidden = true;
    status.focus();
    return;
  }

  button.disabled = false;
  if (response.status === 429) {
    status.textContent = "Please wait a minute before trying again.";
  } else if (response.status === 400) {
    status.textContent = "Check your email address and event details and try again.";
  } else {
    status.textContent = "We couldn’t send your enquiry. Try again later or email us directly.";
  }
};
form.hidden = false;
