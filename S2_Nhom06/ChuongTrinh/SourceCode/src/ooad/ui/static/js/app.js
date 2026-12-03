import { api, notice } from "./common.js";
import { products } from "./products.js";
import { customers, employees } from "./people.js";
import { documents } from "./trades.js";
import { inventory, reports } from "./reports.js";
const section = document.querySelector(".shell").dataset.section;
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
