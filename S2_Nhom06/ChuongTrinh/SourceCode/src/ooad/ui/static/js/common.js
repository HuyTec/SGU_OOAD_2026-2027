export const apiRoot = "/api/v1";
export async function api(path, method = "GET", body) {
  const response = await fetch(apiRoot + path, {
    method,
    headers:
      body === undefined
        ? {}
        : {
            "Content-Type": "application/json",
          },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (response.status === 204) return null;
  let result;
  try {
    result = await response.json();
  } catch {
    throw new Error("Chưa nhận được phản hồi từ hệ thống. Vui lòng thử lại.");
  }
  const labels = {
    full_name: "Họ tên",
    phone: "Số điện thoại",
    address: "Địa chỉ",
    email: "Email",
    position: "Chức vụ",
    hired_on: "Ngày vào làm",
    username: "Tên đăng nhập",
    password: "Mật khẩu",
    quantity: "Số lượng",
    unit_price: "Đơn giá",
    received: "Số tiền nhận",
    image_data: "Hình ảnh",
    price: "Giá bán",
    reason: "Lý do",
    actual: "Số lượng thực tế",
    sizes: "Kích cỡ",
    code: "Mã sản phẩm",
    name: "Tên sản phẩm",
    method: "Phương thức",
  };
  if (!response.ok) {
    if (response.status === 401 && path !== "/login") location.assign("/login");
    const fields = result.error?.fields || [];
    const hint = fields
      .map((k) => labels[k])
      .filter(Boolean)
      .join(", ");
    throw new Error(
      (result.error?.message || "Yêu cầu không thành công.") +
        (hint ? " Vui lòng kiểm tra " + hint + "." : ""),
    );
  }
  return result;
}
export function el(tag, text, cls) {
  const n = document.createElement(tag);
  if (text !== undefined && text !== null) n.textContent = text;
  if (cls) n.className = cls;
  return n;
}
export function notice(message, error = false, root = document) {
  const n = root.querySelector("#notice,.notice");
  if (n) {
    n.hidden = !message;
    n.textContent = message;
    n.classList.toggle("error", error);
  }
}
export function action(text, task, cls = "") {
  const b = el("button", text, cls);
  b.type = "button";
  b.addEventListener("click", async () => {
    b.disabled = true;
    try {
      await task();
    } catch (e) {
      notice(e.message, true, document.querySelector("dialog[open]") || document);
    } finally {
      b.disabled = false;
    }
  });
  return b;
}
export function field(name, label, opts = {}) {
  const wrap = el("label", label);
  let c;
  if (opts.options) {
    c = el("select");
    for (const [v, l] of opts.options) {
      const o = el("option", l);
      o.value = v;
      c.append(o);
    }
  } else if (opts.type === "textarea") {
    c = el("textarea");
  } else {
    c = el("input");
    c.type = opts.type || "text";
  }
  c.name = name;
  c.setAttribute("aria-label", label);
  c.value = opts.value ?? "";
  if (opts.required) c.required = true;
  if (opts.max) c.maxLength = opts.max;
  if (opts.min !== undefined) c.min = opts.min;
  if (opts.step) c.step = opts.step;
  if (opts.placeholder) c.placeholder = opts.placeholder;
  if (opts.type === "checkbox") {
    c.checked = Boolean(opts.value);
    wrap.className = "check";
    wrap.prepend(c);
  } else wrap.append(c);
  return wrap;
}
export function form(fields, save, submit = "Lưu", cancel = null, cls = "grid") {
  const f = el("form"),
    grid = el("div", null, cls);
  grid.append(...fields);
  f.append(grid);
  const tools = el("div", null, "actions");
  if (cancel) tools.append(action("Hủy", cancel));
  const b = el("button", submit, "primary");
  b.type = "submit";
  tools.append(b);
  f.append(tools);
  f.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (b.disabled) return;
    b.disabled = true;
    try {
      await save(Object.fromEntries(new FormData(f)), f);
    } catch (err) {
      notice(err.message, true, f.closest("dialog") || document);
    } finally {
      b.disabled = false;
    }
  });
  return f;
}
export function panel(...children) {
  const section = el("section", null, "panel");
  section.append(...children);
  return section;
}
export function buttons(...items) {
  const n = el("div", null, "actions");
  n.append(...items.filter(Boolean));
  return n;
}
export function table(headers, rows, empty = "Không có kết quả phù hợp.") {
  const wrap = el("div", null, "scroll"),
    t = el("table", null, "data"),
    head = t.createTHead().insertRow();
  headers.forEach((h) => head.append(el("th", h)));
  const b = t.createTBody();
  for (const values of rows) {
    const tr = b.insertRow();
    for (const value of values) {
      const cell = tr.insertCell();
      cell.dataset.label = headers[cell.cellIndex];
      if (value instanceof Node) cell.append(value);
      else cell.textContent = value ?? "—";
    }
  }
  wrap.append(t);
  if (!rows.length) wrap.append(el("p", empty, "empty"));
  return wrap;
}
export function details(pairs) {
  const d = el("dl", null, "kv");
  for (const [k, v] of pairs) {
    d.append(el("dt", k), el("dd", v ?? "—"));
  }
  return d;
}
export const screen = document.querySelector("#screen");
export const manager = document.querySelector(".shell")?.dataset.role === "QuanLy";
export function show(title, ...nodes) {
  document.querySelector("#heading").textContent = title;
  screen.replaceChildren(...nodes);
  notice("");
}
export function modal(title, ...nodes) {
  const d = document.querySelector("#modal"),
    body = d.querySelector("#modal-body"),
    msg = el("p", null, "notice");
  msg.hidden = true;
  msg.setAttribute("role", "alert");
  const heading = el("h2", title);
  heading.id = "modal-title";
  d.setAttribute("aria-labelledby", heading.id);
  body.replaceChildren(heading, msg, ...nodes);
  if (!d.open) d.showModal();
  return d;
}
export function close() {
  document.querySelector("#modal").close();
}
export function confirmAction(title, run) {
  modal(
    title,
    buttons(
      action("Hủy", close),
      action(
        "Xác nhận",
        async () => {
          await run();
          close();
        },
        "primary",
      ),
    ),
  );
}
export function filters(fields, run, create = null) {
  const f = form(fields, run, "Tìm kiếm", null, "filters");
  f.className = "filter-form";
  if (create) {
    f.querySelector("[type=submit]").classList.remove("primary");
    f.querySelector(".actions").append(create);
  }
  return panel(f);
}
export function query(values) {
  const p = new URLSearchParams();
  for (const [k, v] of Object.entries(values))
    if (v !== "" && v !== undefined && v !== null) p.set(k, v);
  return p.size ? "?" + p : "";
}
export function ident(prefix, id) {
  return prefix + String(id).padStart(3, "0");
}
export function parseId(value, prefix) {
  if (!value) return "";
  const s = String(value)
    .trim()
    .replace(new RegExp("^" + prefix, "i"), "");
  if (!/^\d+$/.test(s)) throw new Error("Mã tra cứu không hợp lệ.");
  return s;
}
export const texts = {
  QuanLy: "Quản lý",
  NhanVien: "Nhân viên",
  ChoXacNhan: "Chờ xác nhận",
  DaXacNhan: "Đã xác nhận",
  DaHuy: "Đã hủy",
  ChoThanhToan: "Chờ thanh toán",
  DaThanhToan: "Đã thanh toán",
  DangHoatDong: "Đang hoạt động",
  VoHieuHoa: "Bị vô hiệu hóa",
  HetHang: "Hết hàng",
  SapHet: "Sắp hết",
  ConHang: "Còn hàng",
  TienMat: "Tiền mặt",
  ChuyenKhoan: "Chuyển khoản",
};
export const states = (...keys) => [["", "Tất cả"], ...keys.map((k) => [k, texts[k]])];
export function cents(value) {
  const [a, b = ""] = String(value ?? 0).split(".");
  return BigInt(a || "0") * 100n + BigInt(b.padEnd(2, "0").slice(0, 2) || 0);
}
export function displayCents(n) {
  const whole = (n / 100n).toLocaleString("vi-VN"),
    fraction = n % 100n;
  return whole + (fraction ? "," + String(fraction).padStart(2, "0") : "") + " ₫";
}
export const currency = (v) => displayCents(cents(v));
export function stamp(v) {
  return v
    ? new Date(v.endsWith("Z") ? v : v + "Z").toLocaleString("vi-VN", {
        timeZone: "Asia/Ho_Chi_Minh",
        hour12: false,
      })
    : "—";
}
export function productImage(value, name) {
  if (!value) return null;
  try {
    const url = new URL(value, document.baseURI);
    if (!["https:", "http:"].includes(url.protocol)) return null;
    const image = el("img");
    image.className = "thumb";
    image.alt = name;
    image.src = url.href;
    return image;
  } catch {
    return null;
  }
}
