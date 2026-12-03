import {
  action,
  api,
  buttons,
  confirmAction,
  currency,
  details,
  el,
  field,
  filters,
  form,
  manager,
  notice,
  panel,
  productImage,
  query,
  show,
  table,
} from "./common.js";
export async function products(params = {}) {
  const rows = await api("/products" + query(params));
  const finder = filters(
    [
      field("code", "Mã sản phẩm", {
        value: params.code,
      }),
      field("name", "Tên sản phẩm", {
        value: params.name,
      }),
      field("category", "Loại sản phẩm", {
        value: params.category,
      }),
    ],
    (v) => products(v),
    manager && action("Thêm sản phẩm", () => productForm(), "primary"),
  );
  show(
    "Sản phẩm",
    finder,
    panel(
      table(
        ["Mã sản phẩm", "Tên sản phẩm", "Loại", "Đơn vị", "Giá bán", "Hiển thị", ""],
        rows.map((p) => [
          p.code,
          p.name,
          p.category,
          p.unit,
          currency(p.price),
          p.is_visible ? "Đang hiển thị" : "Đã ẩn",
          action("Xem", () => detail(p.code, params)),
        ]),
      ),
    ),
  );
}
async function detail(code, params = {}) {
  const p = await api("/products/" + encodeURIComponent(code));
  const info = panel(
    el("h2", p.name),
    details([
      ["Mã sản phẩm", p.code],
      ["Loại sản phẩm", p.category],
      ["Đơn vị tính", p.unit],
      ["Giá bán", currency(p.price)],
      ["Mô tả", p.description],
      ["Hiển thị", p.is_visible ? "Đang hiển thị" : "Đã ẩn"],
      ["Ngưỡng cảnh báo", p.low_stock_threshold],
    ]),
  );
  const image = productImage(p.image_url, p.name);
  if (image) info.append(image);
  const list = table(
    ["Kích cỡ", "Số lượng tồn"],
    Object.entries(p.stock_by_size),
    "Chưa có kích cỡ.",
  );
  info.append(
    buttons(
      action("Quay lại", () => products(params)),
      manager && action("Sửa sản phẩm", () => productForm(p, params)),
      manager &&
        action(p.is_visible ? "Ẩn sản phẩm" : "Hiển thị lại", () =>
          confirmAction(p.is_visible ? "Ẩn sản phẩm này?" : "Hiển thị lại sản phẩm?", async () => {
            await api(
              "/products/visibility" +
                query({
                  code,
                }),
              "PUT",
              {
                visible: !p.is_visible,
              },
            );
            await products(params);
            notice("Đã cập nhật trạng thái hiển thị.");
          }),
        ),
    ),
  );
  show("Thông tin sản phẩm", info, panel(el("h2", "Tồn theo kích cỡ"), list));
}
function productForm(p = null, params = {}) {
  const fields = [
    field("code", "Mã sản phẩm", {
      value: p?.code,
      required: true,
      max: 30,
    }),
    field("name", "Tên sản phẩm", {
      value: p?.name,
      required: true,
      max: 150,
    }),
    field("category", "Loại sản phẩm", {
      value: p?.category,
      max: 100,
    }),
    field("unit", "Đơn vị tính", {
      value: p?.unit,
      max: 30,
    }),
    field("price", "Giá bán", {
      value: p?.price,
      type: "number",
      required: true,
      step: ".01",
      min: 0,
    }),
    field("description", "Mô tả", {
      value: p?.description,
      type: "textarea",
    }),
  ];
  let picker = null;
  if (!p) {
    const pictureField = field("image_file", "Hình ảnh", { type: "file" });
    picker = pictureField.querySelector("input");
    picker.accept = "image/png,image/jpeg";
    fields.push(pictureField);
  }
  if (p) fields[0].querySelector("input").disabled = true;
  const sizes = el("div"),
    list = el("div", null, "size-list");
  sizes.append(el("h3", "Kích cỡ"), list);
  function addSize(value = "") {
    const row = el("div", null, "row");
    row.append(
      field("size", "Kích cỡ", {
        value,
        max: 50,
        required: true,
      }),
      action("Bỏ", () => row.remove()),
    );
    list.append(row);
  }
  Object.keys(p?.stock_by_size || {}).forEach(addSize);
  sizes.append(action("Thêm kích cỡ", () => addSize()));
  fields.push(sizes);
  const back = () => products(params);
  show(
    p ? "Sửa sản phẩm" : "Thêm sản phẩm",
    panel(
      form(
        fields,
        async (v, f) => {
          delete v.size;
          delete v.image_file;
          const file = picker?.files[0];
          if (file) {
            if (file.size > 2 * 1024 * 1024) throw new Error("Ảnh vượt giới hạn 2 MiB.");
            const uri = await new Promise((resolve, reject) => {
              const reader = new FileReader();
              reader.onload = () => resolve(reader.result);
              reader.onerror = () => reject(new Error("Không đọc được ảnh đã chọn."));
              reader.readAsDataURL(file);
            });
            v.image_data = uri.split(",")[1];
          }
          v.sizes = new FormData(f).getAll("size");
          await api(
            p ? "/products/" + encodeURIComponent(p.code) : "/products",
            p ? "PATCH" : "POST",
            v,
          );
          await products(params);
          notice("Đã lưu sản phẩm.");
        },
        "Lưu",
        back,
      ),
    ),
  );
}
