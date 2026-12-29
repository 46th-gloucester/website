const button = document.querySelector("header button");
const navigation = document.getElementById("navigation");
const mobile = matchMedia("(max-width: 48rem)");

function showMenu(open) {
  button.hidden = !mobile.matches;
  button.setAttribute("aria-expanded", open);
  navigation.hidden = mobile.matches && !open;
}

button.onclick = () => showMenu(navigation.hidden);
mobile.onchange = () => showMenu(false);
document.addEventListener("keydown", event => {
  if (event.key === "Escape" && !button.hidden && !navigation.hidden) {
    showMenu(false);
    button.focus();
  }
});

showMenu(false);
