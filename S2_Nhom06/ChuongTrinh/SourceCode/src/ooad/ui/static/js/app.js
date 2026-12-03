import { api, notice } from "./common.js";
import { products } from "./products.js";
import { customers, employees } from "./people.js";
import { documents } from "./trades.js";
import { inventory, reports } from "./reports.js";
const section = document.querySelector(".shell").dataset.section;
const nav = document.querySelector(".sidebar nav");
const currentLink = nav.querySelector('[aria-current="page"]');
new ResizeObserver(() => {
  if (nav.scrollWidth <= nav.clientWidth) return;
  const left = currentLink.offsetLeft;
  const right = left + currentLink.offsetWidth;
  if (left < nav.scrollLeft) nav.scrollLeft = left;
  else if (right > nav.scrollLeft + nav.clientWidth) nav.scrollLeft = right - nav.clientWidth;
}).observe(nav);
const load = {
  products,
  customers,
  employees,
  orders: () => documents("orders"),
  receipts: () => documents("receipts"),
  inventory,
  reports,
};
document.querySelector("#logout").addEventListener("click", async () => {
  try {
    await api("/logout", "POST");
    location.replace("/login");
  } catch (e) {
    notice(e.message, true);
  }
});
load[section]().catch((e) => notice(e.message, true));
