import {
  action,
  api,
  buttons,
  close,
  confirmAction,
  currency,
  details,
  el,
  field,
  filters,
  form,
  ident,
  manager,
  modal,
  notice,
  panel,
  query,
  show,
  stamp,
  states,
  table,
  texts,
} from "./common.js";
import { documentDetail } from "./trades.js";
export async function customers(q = "") {
  const rows = await api(
      "/customers" +
        query({
          q,
        }),
    ),
    toolbar = filters(
      [
        field("q", "Tìm khách hàng", {
          value: q,
          placeholder: "Mã, họ tên hoặc số điện thoại",
        }),
      ],
      (v) => customers(v.q),
    );
  toolbar.append(
    action(
      "Thêm khách hàng",
      () =>
        customerForm(null, async () => {
          await customers();
          notice("Đã lưu hồ sơ khách hàng.");
        }),
      "primary",
    ),
  );
  show(
    "Khách hàng",
    toolbar,
    panel(
      table(
        ["Mã khách", "Họ tên", "Số điện thoại", "Địa chỉ", ""],
        rows.map((c) => [
          ident("KH", c.id),
          c.full_name,
          c.phone,
          c.address,
          action("Xem", () => customerDetail(c.id, q)),
        ]),
      ),
    ),
  );
}
export function customerForm(customer, onSave, dialog = false) {
  const fields = [
    field("full_name", "Họ tên", {
      value: customer?.full_name,
      required: true,
      max: 150,
    }),
    field("phone", "Số điện thoại", {
      value: customer?.phone,
      max: 20,
    }),
    field("address", "Địa chỉ", {
      value: customer?.address,
      max: 255,
    }),
  ];
  const name = customer ? "Cập nhật khách hàng" : "Thêm khách hàng";
  const content = form(
    fields,
    async (v) => {
      const saved = await api(
        customer ? "/customers/" + customer.id : "/customers",
        customer ? "PUT" : "POST",
        v,
      );
      if (dialog) close();
      await onSave(saved);
    },
    "Lưu",
    dialog ? close : () => customers(),
  );
  if (dialog) modal(name, content);
  else show(name, panel(content));
}
async function customerDetail(id, q = "") {
  const c = await api("/customers/" + id),
    history = panel(el("h2", "Lịch sử mua hàng"));
  history.append(
    action("Xem lịch sử mua", async () => {
      const rows = await api("/customers/" + id + "/history");
      history.replaceChildren(
        el("h2", "Lịch sử mua hàng"),
        table(
          ["Mã đơn", "Ngày lập", "Tổng tiền", "Trạng thái", ""],
          rows.map((d) => [
            ident("DH", d.id),
            stamp(d.created_at),
            currency(d.total_amount),
            texts[d.status],
            action("Xem đơn", () => documentDetail("orders", d.id, () => customerDetail(id, q))),
          ]),
          "Khách hàng chưa có đơn đã thanh toán.",
        ),
      );
    }),
  );
  show(
    "Thông tin khách hàng",
    panel(
      el("h2", c.full_name),
      details([
        ["Mã", ident("KH", id)],
        ["Số điện thoại", c.phone],
        ["Địa chỉ", c.address],
      ]),
      buttons(
        action("Quay lại", () => customers(q)),
        manager &&
          action("Cập nhật", () =>
            customerForm(c, async () => {
              await customers(q);
              notice("Đã cập nhật thông tin khách hàng.");
            }),
          ),
      ),
    ),
    history,
  );
}
export async function employees(q = "", status = "DangHoatDong") {
  const rows = await api(
    "/employees" +
      query({
        q,
        status,
        all_states: status === "" ? "true" : "",
      }),
  );
  const bar = filters(
    [
      field("q", "Mã hoặc họ tên", {
        value: q,
      }),
      field("status", "Trạng thái tài khoản", {
        value: status,
        options: states("DangHoatDong", "VoHieuHoa"),
      }),
    ],
    (v) => employees(v.q, v.status),
  );
  bar.append(action("Thêm nhân viên", () => employeeForm(), "primary"));
  show(
    "Nhân viên",
    bar,
    panel(
      table(
        ["Mã", "Họ tên", "Số điện thoại", "Chức vụ", "Trạng thái", ""],
        rows.map((s) => [
          ident("NV", s.id),
          s.profile.full_name,
          s.profile.phone,
          s.profile.position,
          texts[s.status],
          action("Xem", () => staffDetail(s.id, q, status)),
        ]),
        "Không có nhân viên phù hợp.",
      ),
    ),
  );
}
async function staffDetail(id, q = "", status = "DangHoatDong") {
  const s = await api("/employees/" + id),
    p = s.profile;
  const change = async (wanted, verb) => {
    const current = await api("/employees/" + id);
    if (current.status === wanted) {
      notice("Trạng thái đã chọn trùng trạng thái hiện tại.", true);
      return;
    }
    confirmAction(verb + " tài khoản " + s.username + "?", async () => {
      await api("/employees/" + id + "/status", "PUT", {
        status: wanted,
      });
      await employees(q, status);
      notice("Thay đổi trạng thái tài khoản thành công.");
    });
  };
  show(
    "Thông tin nhân viên",
    panel(
      el("h2", p.full_name),
      details([
        ["Mã nhân viên", ident("NV", id)],
        ["Trạng thái tài khoản", texts[s.status]],
        ["Số điện thoại", p.phone],
        ["Email", p.email],
        ["Chức vụ", p.position],
        ["Ngày vào làm", p.hired_on],
      ]),
      buttons(
        action("Quay lại", () => employees(q, status)),
        action("Sửa hồ sơ", async () => employeeForm(await api("/employees/" + id), q, status)),
        action("Vô hiệu hóa", () => change("VoHieuHoa", "Vô hiệu hóa"), "danger"),
        action("Kích hoạt lại", () => change("DangHoatDong", "Kích hoạt lại")),
      ),
    ),
  );
}
function employeeForm(s = null, q = "", status = "DangHoatDong") {
  const p = s?.profile,
    fields = [
      field("full_name", "Họ tên", {
        value: p?.full_name,
        required: true,
        max: 150,
      }),
      field("phone", "Số điện thoại", {
        value: p?.phone,
        required: true,
        max: 20,
      }),
      field("email", "Email", {
        type: "email",
        value: p?.email,
        required: true,
        max: 254,
      }),
      field("position", "Chức vụ", {
        value: p?.position,
        required: true,
        max: 100,
      }),
      field("hired_on", "Ngày vào làm", {
        type: "date",
        value: p?.hired_on,
        required: true,
      }),
    ];
  if (!s)
    fields.push(
      field("username", "Tên đăng nhập", {
        required: true,
        max: 100,
      }),
      field("password", "Mật khẩu ban đầu", {
        type: "password",
        required: true,
      }),
    );
  show(
    s ? "Sửa thông tin nhân viên" : "Thêm nhân viên",
    panel(
      form(
        fields,
        async (v) => {
          await api(s ? "/employees/" + s.id : "/employees", s ? "PUT" : "POST", v);
          await employees(q, status);
          notice(s ? "Cập nhật thông tin nhân viên thành công." : "Thêm nhân viên thành công.");
        },
        "Lưu",
        () => employees(q, status),
      ),
    ),
  );
}
