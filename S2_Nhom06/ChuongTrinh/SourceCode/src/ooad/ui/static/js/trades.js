import {
  action,
  api,
  buttons,
  cents,
  close,
  confirmAction,
  currency,
  details,
  displayCents,
  el,
  field,
  filters,
  form,
  ident,
  manager,
  modal,
  notice,
  panel,
  parseId,
  query,
  show,
  stamp,
  states,
  table,
  texts,
} from "./common.js";
import { customerForm } from "./people.js";
const config = {
  orders: {
    title: "Bán hàng và đơn hàng",
    prefix: "DH",
    states: states("ChoThanhToan", "DaThanhToan", "DaHuy"),
  },
  receipts: {
    title: "Nhập hàng",
    prefix: "PN",
    states: states("ChoXacNhan", "DaXacNhan", "DaHuy"),
  },
};
export async function documents(kind, params = {}) {
  const setting = config[kind],
    sale = kind === "orders",
    values = {
      ...params,
      id: parseId(params.id, setting.prefix),
    };
  if (sale) values.customer_id = parseId(params.customer_id, "KH");
  const rows = await api("/" + kind + query(values));
  const fields = [
    field("id", sale ? "Mã đơn" : "Mã phiếu", {
      value: params.id,
    }),
    field("status", "Trạng thái", {
      value: params.status,
      options: setting.states,
    }),
  ];
  if (sale)
    fields.push(
      field("customer_id", "Mã khách hàng", {
        value: params.customer_id,
      }),
      field("start", "Từ ngày lập", {
        type: "date",
        value: params.start,
      }),
      field("end", "Đến ngày lập", {
        type: "date",
        value: params.end,
      }),
    );
  const bar = filters(
    fields,
    (v) => documents(kind, v),
    (sale ? !manager : manager) &&
      action(
        sale ? "Lập đơn hàng" : "Lập phiếu nhập",
        () => (sale ? saleDraft() : receiptDraft()),
        "primary",
      ),
  );
  show(
    setting.title,
    bar,
    panel(
      table(
        [
          sale ? "Mã đơn" : "Mã phiếu",
          "Ngày lập",
          "Người lập",
          ...(sale ? ["Khách hàng"] : []),
          "Tổng tiền",
          "Trạng thái",
          "",
        ],
        rows.map((d) => [
          ident(setting.prefix, d.id),
          stamp(d.created_at),
          ident("NV", d.creator_id),
          ...(sale ? [ident("KH", d.customer_id)] : []),
          currency(d.total_amount),
          texts[d.status],
          action("Xem", () => documentDetail(kind, d.id, () => documents(kind, params))),
        ]),
        sale ? "Chưa có đơn phù hợp." : "Chưa có phiếu nhập phù hợp.",
      ),
    ),
  );
}
export async function documentDetail(kind, id, back = () => documents(kind)) {
  const d = await api("/" + kind + "/" + id),
    sale = kind === "orders",
    pending = d.status === (sale ? "ChoThanhToan" : "ChoXacNhan"),
    prefix = config[kind].prefix;
  const pairs = [
    ["Mã", ident(prefix, d.id)],
    ["Trạng thái", texts[d.status]],
    ["Người lập", ident("NV", d.creator_id)],
    ["Thời điểm lập", stamp(d.created_at)],
    ["Tổng tiền", currency(d.total_amount)],
  ];
  if (sale) pairs.push(["Khách hàng", ident("KH", d.customer_id)]);
  if (d.confirmed_at)
    pairs.push(
      ["Người xác nhận", ident("NV", d.confirmed_by_id)],
      ["Thời điểm xác nhận", stamp(d.confirmed_at)],
    );
  if (d.paid_at)
    pairs.push(
      ["Phương thức", texts[d.payment_method]],
      ["Số tiền nhận", currency(d.amount_received)],
      ["Người thanh toán", ident("NV", d.paid_by_id)],
      ["Thời điểm thanh toán", stamp(d.paid_at)],
    );
  if (d.cancelled_at)
    pairs.push(
      ["Người hủy", ident("NV", d.cancelled_by_id)],
      ["Thời điểm hủy", stamp(d.cancelled_at)],
    );
  const mutate = async (op, msg) => {
    await api("/" + kind + "/" + id + "/" + op, "POST");
    if (op === "cancel") await back();
    else await documentDetail(kind, id, back);
    notice(msg);
  };
  async function readPending() {
    const current = await api("/" + kind + "/" + id);
    if (current.status !== (sale ? "ChoThanhToan" : "ChoXacNhan")) {
      await documentDetail(kind, id, back);
      throw new Error(sale ? "Đơn không còn Chờ thanh toán." : "Phiếu không còn Chờ xác nhận.");
    }
    return current;
  }
  const cancel = async () => {
    await readPending();
    confirmAction(sale ? "Xác nhận hủy đơn hàng?" : "Xác nhận hủy phiếu nhập?", () =>
      mutate("cancel", sale ? "Hủy đơn hàng thành công." : "Hủy phiếu nhập thành công."),
    );
  };
  const confirmReceipt = async () => {
    const current = await readPending();
    if (!current.lines.length) throw new Error("Phiếu chưa có dòng hợp lệ.");
    confirmAction("Xác nhận nhập hàng?", () => mutate("confirm", "Xác nhận nhập hàng thành công."));
  };
  const collect = async () => {
    const current = await readPending();
    if (!current.lines.length) throw new Error("Đơn chưa có dòng hàng.");
    payment(current, back);
  };
  const controls = buttons(
    action("Quay lại", back),
    pending &&
      (sale || manager) &&
      action(sale ? "Hủy đơn hàng" : "Hủy phiếu nhập", cancel, "danger"),
    pending && !sale && manager && action("Xác nhận nhập hàng", confirmReceipt, "primary"),
    pending && sale && !manager && action("Xác nhận thanh toán", collect, "primary"),
  );
  show(
    sale ? "Chi tiết đơn hàng" : "Chi tiết phiếu nhập",
    panel(details(pairs)),
    panel(
      table(
        [...(sale ? [] : ["Dòng"]), "Mã sản phẩm", "Kích cỡ", "Số lượng", "Đơn giá", "Thành tiền"],
        d.lines.map((l) => [
          ...(sale ? [] : [l.line_number]),
          l.product_code,
          l.size,
          l.quantity,
          currency(l.unit_price),
          currency(l.line_total),
        ]),
      ),
      controls,
    ),
  );
}
function payment(d, back) {
  const fields = [
    field("method", "Phương thức", {
      options: [
        ["", "Chọn phương thức"],
        ["TienMat", "Tiền mặt"],
        ["ChuyenKhoan", "Chuyển khoản"],
      ],
      required: true,
    }),
    field("received", "Số tiền nhận", {
      type: "number",
      step: ".01",
      min: 0,
      required: true,
    }),
    field("confirmed", "Tôi xác nhận đã nhận tiền", {
      type: "checkbox",
    }),
  ];
  const content = form(
    fields,
    async (v, f) => {
      await api("/orders/" + d.id + "/pay", "POST", {
        method: v.method,
        received: v.received,
        confirmed: f.elements.confirmed.checked,
      });
      close();
      await documentDetail("orders", d.id, back);
      notice("Thanh toán thành công.");
    },
    "Xác nhận thanh toán",
    close,
  );
  modal(
    "Thanh toán · " + ident("DH", d.id),
    details([["Tổng tiền", currency(d.total_amount)]]),
    content,
  );
}
function draftTotal(amount) {
  const row = el("div", null, "draft-total");
  row.append(el("b", "Tổng giá trị"), amount);
  return row;
}
async function receiptDraft() {
  const catalog = await api("/products"),
    lines = [];
  const product = field("product_code", "Sản phẩm", {
    options: [["", "Chọn sản phẩm"], ...catalog.map((p) => [p.code, p.code + " · " + p.name])],
    required: true,
  });
  const size = field("size", "Kích cỡ", {
      options: [],
      required: true,
    }),
    sizeSelect = size.querySelector("select");
  function changeProduct() {
    const p = catalog.find((x) => x.code === product.querySelector("select").value);
    sizeSelect.replaceChildren();
    const sizes = Object.keys(p?.stock_by_size || {});
    sizeSelect.disabled = sizes.length === 0;
    add.querySelector("[type=submit]").disabled = sizeSelect.disabled;
    if (sizeSelect.disabled) {
      sizeSelect.add(new Option(p ? "Sản phẩm chưa có kích cỡ" : "Chọn sản phẩm trước", ""));
    } else {
      for (const name of sizes) sizeSelect.add(new Option(name, name));
    }
  }
  product.querySelector("select").addEventListener("change", changeProduct);
  const quantity = field("quantity", "Số lượng", {
    type: "number",
    min: 1,
    step: "1",
    value: 1,
    required: true,
  });
  const price = field("price", "Đơn giá nhập", {
    type: "number",
    min: ".01",
    step: ".01",
    required: true,
  });
  const list = el("div"),
    total = el("strong");
  function refresh() {
    list.replaceChildren(
      table(
        ["Sản phẩm", "Kích cỡ", "Số lượng", "Đơn giá nhập", "Thành tiền", ""],
        lines.map((l, i) => [
          l.name,
          l.size,
          l.quantity,
          currency(l.unit_price),
          displayCents(cents(l.unit_price) * BigInt(l.quantity)),
          action("Bỏ", () => {
            lines.splice(i, 1);
            refresh();
          }),
        ]),
        "Chưa có dòng hàng.",
      ),
    );
    total.textContent = displayCents(
      lines.reduce((sum, l) => sum + cents(l.unit_price) * BigInt(l.quantity), 0n),
    );
  }
  const add = form(
    [product, size, quantity, price],
    (v) => {
      const p = catalog.find((x) => x.code === v.product_code),
        q = Number(v.quantity);
      if (
        !p ||
        !Object.hasOwn(p.stock_by_size, v.size) ||
        !Number.isSafeInteger(q) ||
        q < 1 ||
        cents(v.price) <= 0n
      )
        throw new Error("Dòng nhập không hợp lệ.");
      lines.push({
        product_code: p.code,
        name: p.name,
        size: v.size,
        quantity: q,
        unit_price: v.price,
      });
      refresh();
    },
    "Thêm dòng",
    null,
    "filters",
  );
  add.className = "receipt-line";
  changeProduct();
  const save = async () => {
    if (!lines.length) throw new Error("Phiếu nhập cần ít nhất một dòng hàng.");
    const d = await api("/receipts", "POST", {
      lines: lines.map(({ name, ...line }) => line),
    });
    await documentDetail("receipts", d.id);
    notice("Lập phiếu nhập thành công.");
  };
  show(
    "Lập phiếu nhập",
    panel(add),
    panel(
      list,
      draftTotal(total),
      buttons(
        action("Hủy", () => documents("receipts")),
        action("Lưu phiếu", save, "primary"),
      ),
    ),
  );
  refresh();
}
async function saleDraft() {
  const catalog = await api("/products?visible=true"),
    lines = [];
  let customer = null;
  const selected = el("p", "Chưa chọn khách hàng.", "muted"),
    draftList = el("div", null, "cart-lines"),
    total = el("strong"),
    items = el("div", null, "tiles"),
    find = field("search", "Tìm sản phẩm", {
      placeholder: "Nhập mã hoặc tên sản phẩm",
    });
  const pick = async (id) => {
    customer = await api("/customers/" + id);
    selected.textContent = ident("KH", id) + " · " + customer.full_name;
  };
  async function selectCustomer(keyword = "") {
    const people = await api("/customers" + query({ q: keyword }));
    const search = filters(
      [
        field("q", "Tìm khách hàng", {
          value: keyword,
          placeholder: "Mã, họ tên hoặc số điện thoại",
        }),
      ],
      (v) => selectCustomer(v.q),
    );
    const sel = field("customer_id", "Khách hàng", {
      required: true,
      options: [
        ["", "Chọn khách hàng"],
        ...people.map((c) => [c.id, ident("KH", c.id) + " · " + c.full_name + " · " + c.phone]),
      ],
      value: customer?.id,
    });
    const pickExisting = form(
      [sel],
      async (v) => {
        await pick(v.customer_id);
        close();
      },
      "Chọn",
      close,
    );
    const addCustomer = action("Thêm khách hàng mới", () =>
      customerForm(null, (c) => pick(c.id), true),
    );
    const empty = el("p", "Không tìm thấy khách hàng phù hợp.", "empty");
    modal(
      "Chọn khách hàng",
      search,
      ...(people.length ? [pickExisting] : [empty, action("Hủy", close)]),
      addCustomer,
    );
  }
  function refresh() {
    draftList.replaceChildren(
      table(
        ["Sản phẩm", "Cỡ", "Số lượng", "Đơn giá", "Thành tiền", ""],
        lines.map((l, i) => [
          l.name,
          l.size,
          l.quantity,
          currency(l.price),
          displayCents(cents(l.price) * BigInt(l.quantity)),
          action("Bỏ", () => {
            lines.splice(i, 1);
            refresh();
          }),
        ]),
        "Chưa có dòng hàng.",
      ),
    );
    total.textContent = displayCents(
      lines.reduce((s, l) => s + cents(l.price) * BigInt(l.quantity), 0n),
    );
  }
  function choose(p) {
    const sizes = Object.keys(p.stock_by_size);
    if (!sizes.length) throw new Error("Sản phẩm chưa có kích cỡ.");
    const fs = [
      field("size", "Kích cỡ", {
        options: sizes.map((s) => [s, s]),
        value: sizes[0],
        required: true,
      }),
      field("quantity", "Số lượng", {
        value: 1,
        type: "number",
        min: 1,
        step: "1",
        required: true,
      }),
    ];
    modal(
      p.name,
      form(
        fs,
        (v) => {
          const q = Number(v.quantity);
          if (!Number.isSafeInteger(q) || q <= 0) throw new Error("Số lượng không hợp lệ.");
          const existing = lines.find((l) => l.product_code === p.code && l.size === v.size);
          if (existing) {
            if (!Number.isSafeInteger(existing.quantity + q))
              throw new Error("Số lượng vượt giới hạn hiển thị.");
            existing.quantity += q;
          } else
            lines.push({
              product_code: p.code,
              name: p.name,
              size: v.size,
              quantity: q,
              price: p.price,
            });
          close();
          refresh();
        },
        "Thêm dòng",
        close,
      ),
    );
  }
  function renderCatalog() {
    const key = find.querySelector("input").value.trim().toLocaleLowerCase("vi");
    items.replaceChildren();
    for (const p of catalog.filter((p) =>
      (p.code + " " + p.name).toLocaleLowerCase("vi").includes(key),
    )) {
      const b = action("", () => choose(p), "tile");
      b.append(
        el("small", p.code),
        el("strong", p.name),
        el("b", currency(p.price)),
        el(
          "small",
          Object.entries(p.stock_by_size)
            .map(([size, qty]) => size + " " + qty)
            .join(" · "),
        ),
      );
      items.append(b);
    }
    if (!items.childNodes.length) items.append(el("p", "Không có sản phẩm phù hợp.", "empty"));
  }
  find.querySelector("input").addEventListener("input", renderCatalog);
  renderCatalog();
  const cart = panel(el("h2", "Đơn hàng mới"));
  const customerRow = el("div", null, "customer-row");
  customerRow.append(selected, action("Chọn khách hàng", selectCustomer));
  cart.append(customerRow, draftList, draftTotal(total));
  cart.append(
    buttons(
      action("Hủy", () => documents("orders")),
      action(
        "Lưu đơn",
        async () => {
          if (!customer) throw new Error("Vui lòng chọn khách hàng.");
          if (!lines.length) throw new Error("Cần ít nhất một dòng hàng.");
          const payload = {
            lines: lines.map((l) => ({
              product_code: l.product_code,
              size: l.size,
              quantity: l.quantity,
            })),
            customer_id: customer.id,
          };
          const saved = await api("/orders", "POST", payload);
          await documentDetail("orders", saved.id);
          notice("Lập đơn hàng thành công.");
        },
        "primary",
      ),
    ),
  );
  const split = el("div", null, "split");
  split.append(panel(find, items), cart);
  show("Bán hàng tại quầy", split);
  refresh();
}
