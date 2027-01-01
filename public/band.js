const form = document.querySelector(".enquiry form");
const email = document.querySelector(".enquiry a");

form.onsubmit = (event) => {
  event.preventDefault();
  const lines = [];
  for (const [name, value] of new FormData(form)) {
    if (value.trim()) lines.push(`${name}: ${value.trim()}`);
  }
  location.href = `${email.href}?subject=Band%20booking%20enquiry&body=${encodeURIComponent(lines.join("\r\n"))}`;
};
form.hidden = false;
