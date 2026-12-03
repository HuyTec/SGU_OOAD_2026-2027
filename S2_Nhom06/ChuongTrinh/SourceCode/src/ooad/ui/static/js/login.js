import { api, notice } from "./common.js";
const form = document.querySelector("#login");
form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const b = form.querySelector("button");
  b.disabled = true;
  try {
    await api("/login", "POST", Object.fromEntries(new FormData(form)));
    location.replace("/ui/products");
  } catch (err) {
    notice(err.message, true);
  } finally {
    b.disabled = false;
  }
});
