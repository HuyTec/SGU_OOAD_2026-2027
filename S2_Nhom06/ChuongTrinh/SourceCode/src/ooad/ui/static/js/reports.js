import {
  action,
  api,
  buttons,
  close,
  currency,
  details,
  el,
  field,
  filters,
  form,
  ident,
  modal,
  notice,
  panel,
  query,
  show,
  states,
  table,
  texts,
} from "./common.js";
export async function inventory(params = {}) {
  const rows = await api("/inventory" + query(params)),
    bar = filters(
      [
        field("q", "Tìm sản phẩm", {
          value: params.q,
          placeholder: "Mã hoặc tên sản phẩm",
        }),
        field("status", "Tình trạng tồn", {
          value: params.status,
          options: states("SapHet", "HetHang"),
        }),
      ],
      (v) => inventory(v),
    );
  show(
    "Tồn kho",
    bar,
    panel(
      table(
        [
          "Mã sản phẩm",
          "Tên sản phẩm",
          "Loại",
          "Đơn vị",
          "Kích cỡ",
          "SL tồn",
          "Ngưỡng",
          "Tình trạng",
          "",
        ],
        rows.map((b) => [
          b.product_code,
          b.name + (b.is_visible ? "" : " · Ẩn"),
          b.category,
          b.unit,
          b.size,
          b.quantity,
          b.threshold,
          texts[b.status],
          action("Điều chỉnh", () => adjust(b, params)),
        ]),
      ),
    ),
  );
}
async function adjust(selected, params) {
  const b = await api(
    "/inventory/detail" +
      query({
        product_code: selected.product_code,
        size: selected.size,
      }),
  );
  modal(
    "Điều chỉnh tồn kho",
    details([
      ["Sản phẩm", b.name],
      ["Kích cỡ", b.size],
      ["Tồn hiện tại", b.quantity],
    ]),
    form(
      [
        field("actual", "Số lượng thực tế", {
          type: "number",
          min: 0,
          step: "1",
          required: true,
        }),
        field("reason", "Lý do điều chỉnh", {
          type: "textarea",
          max: 500,
          required: true,
        }),
      ],
      async (v) => {
        await api("/inventory/adjust", "POST", {
          product_code: b.product_code,
          size: b.size,
          actual: Number(v.actual),
          reason: v.reason,
        });
        close();
        await inventory(params);
        notice("Điều chỉnh tồn kho thành công.");
      },
      "Lưu",
      close,
    ),
  );
}
const groups = {
  revenue: "Doanh thu",
  sales: "Sản phẩm bán ra",
  inventory: "Tồn kho",
  customers: "Khách mua nhiều",
};
const labels = {
  day: "Ngày thanh toán",
  orders: "Số đơn",
  revenue: "Doanh thu",
  quantity: "Số lượng",
  code: "Mã sản phẩm",
  name: "Tên",
  size: "Kích cỡ",
  amount: "Thành tiền",
  rank: "Hạng",
  id: "Mã khách",
  phone: "Số điện thoại",
  status: "Trạng thái",
  ConHang: "Còn hàng",
  SapHet: "Sắp hết",
  HetHang: "Hết hàng",
};
const columns = {
  revenue: ["day", "orders", "revenue"],
  sales: ["code", "name", "size", "quantity", "amount"],
  inventory: ["code", "name", "size", "quantity", "status"],
  customers: ["rank", "id", "name", "phone", "orders", "amount"],
};
export async function reports(kind = null, params = null) {
  const tabs = el("nav", null, "row report-tabs");
  for (const [key, label] of Object.entries(groups))
    tabs.append(action(label, () => reports(key), key === kind ? "primary" : ""));
  const parts = [panel(tabs)];
  if (!kind) {
    show("Thống kê và báo cáo", ...parts);
    return;
  }
  if (kind !== "inventory") {
    const fs = [
      field("start", "Từ ngày thanh toán", {
        type: "date",
        required: true,
        value: params?.start,
      }),
      field("end", "Đến ngày thanh toán", {
        type: "date",
        required: true,
        value: params?.end,
      }),
    ];
    if (kind === "sales")
      fs.push(
        field("descending", "Thứ tự số lượng", {
          options: [
            ["true", "Giảm dần"],
            ["false", "Tăng dần"],
          ],
          value: params?.descending ?? "true",
        }),
      );
    const options = form(
      fs,
      (v) => reports(kind, v),
      "Xem thống kê",
      () => reports(),
      "filters",
    );
    if (kind === "sales" && params) {
      options.elements.descending.addEventListener("change", () =>
        reports(kind, {
          ...params,
          descending: options.elements.descending.value,
        }).catch((err) => notice(err.message, true)),
      );
    }
    parts.push(panel(options));
  }
  if (kind === "inventory" || params) {
    const r = await api("/reports/" + kind + query(params || {}));
    const stats = el("div", null, "stats");
    for (const [k, v] of Object.entries(r.summary)) {
      const card = el("div", null, "stat");
      card.append(el("small", labels[k] || k), el("strong", k === "revenue" ? currency(v) : v));
      stats.append(card);
    }
    parts.push(stats);
    const keys = columns[kind];
    const data = r.rows.map((row) =>
      keys.map((k) =>
        ["revenue", "amount"].includes(k)
          ? currency(row[k])
          : k === "id"
            ? ident("KH", row[k])
            : k === "status"
              ? texts[row[k]]
              : row[k],
      ),
    );
    parts.push(
      panel(
        table(
          keys.map((k) => labels[k]),
          data,
          kind === "inventory"
            ? "Không có mặt hàng cần cảnh báo."
            : "Không có giao dịch trong khoảng ngày đã chọn.",
        ),
      ),
    );
  }
  show("Thống kê " + groups[kind].toLocaleLowerCase("vi"), ...parts);
}
