const button = document.querySelector("header button");
const navigation = document.getElementById("navigation");
const mobile = matchMedia("(max-width: 48rem)");

function showMenu(open) {
  button.setAttribute("aria-expanded", open);
  navigation.hidden = mobile.matches && !open;
}

function updateLayout() {
  const focused = document.activeElement;
  button.hidden = !mobile.matches;
  showMenu(mobile.matches && navigation.contains(focused));
  if (button.hidden && focused === button) navigation.querySelector("a").focus();
}

button.onclick = () => showMenu(navigation.hidden);
button.onkeydown = navigation.onkeydown = event => {
  if (event.key === "Escape" && mobile.matches && !navigation.hidden) {
    showMenu(false);
    button.focus();
  }
};

mobile.onchange = updateLayout;
updateLayout();
