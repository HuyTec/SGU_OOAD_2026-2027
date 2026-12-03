const { chromium } = require("playwright"),
  { spawn } = require("node:child_process"),
  readline = require("node:readline"),
  path = require("node:path"),
  fs = require("node:fs"),
  assert = require("node:assert/strict");
const root = process.cwd(),
  out = path.resolve(root, "../../../outputs/claude_handoff/ui_evidence");
fs.mkdirSync(out, {
  recursive: true,
});
const python =
  process.env.OOAD_TEST_PYTHON ||
  path.join(root, process.platform === "win32" ? ".venv/Scripts/python.exe" : ".venv/bin/python");
const py = spawn(python, ["-X", "utf8", "-u", path.join(__dirname, "bridge.py")], {
  stdio: ["pipe", "pipe", "inherit"],
  windowsHide: true,
});
const queue = new Map();
let seq = 0;
readline
  .createInterface({
    input: py.stdout,
  })
  .on("line", (s) => {
    const v = JSON.parse(s);
    queue.get(v.id)?.(v);
    queue.delete(v.id);
  });
async function relay(route) {
  const request = route.request(),
    headers = await request.allHeaders(),
    id = ++seq;
  const waiting = new Promise((resolve) => queue.set(id, resolve));
  py.stdin.write(
    JSON.stringify({
      id,
      url: request.url(),
      headers,
      method: request.method(),
      body: request.postDataBuffer()?.toString("base64") || "",
    }) + "\n",
  );
  const result = await waiting;
  if (result.error) throw new Error(result.error);
  await route.fulfill({
    status: result.status,
    headers: result.headers,
    body: Buffer.from(result.body, "base64"),
  });
}
(async () => {
  const browser = await chromium.launch({
    channel: process.env.OOAD_CHROME_CHANNEL || "chrome",
    headless: true,
  });
  const ctx = await browser.newContext({
    viewport: {
      width: 1440,
      height: 900,
    },
    locale: "vi-VN",
  });
  const page = await ctx.newPage();
  page.setDefaultTimeout(7500);
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await ctx.route("**/*", relay);
  const label = (s) =>
      page.getByLabel(s, {
        exact: true,
      }),
    btn = (s) =>
      page.getByRole("button", {
        name: s,
        exact: true,
      }),
    click = (s) => btn(s).click(),
    fill = (s, v) => label(s).fill(v),
    nav = (s) =>
      page
        .getByRole("navigation", {
          name: "Chức năng",
        })
        .getByRole("link", {
          name: s,
          exact: true,
        })
        .click(),
    heading = (s) =>
      page
        .getByRole("heading", {
          name: s,
          exact: true,
        })
        .first()
        .waitFor(),
    msg = (s) =>
      page
        .getByText(s, {
          exact: true,
        })
        .first()
        .waitFor();
  const fit = async () =>
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  async function capture(file) {
    await fit();
    await page.screenshot({
      path: path.join(out, file),
    });
  }
  async function login(name) {
    await fill("Tên đăng nhập", name);
    await fill("Mật khẩu", "Moctest123!");
    await click("Đăng nhập");
    await page
      .getByRole("navigation", {
        name: "Chức năng",
      })
      .waitFor();
  }
  async function logout() {
    await page.locator("header summary").click();
    await click("Đăng xuất");
    await heading("Chào mừng trở lại");
  }
  try {
    await page.goto("http://moc.test/login");
    await heading("Chào mừng trở lại");
    await capture("login-1440x900.png");
    await fill("Tên đăng nhập", "quanly.test");
    await fill("Mật khẩu", "sai");
    await click("Đăng nhập");
    await msg("Tên đăng nhập hoặc mật khẩu không chính xác.");
    await login("quanly.test");
    await click("Thêm sản phẩm");
    await fill("Mã sản phẩm", "TAM");
    await click("Hủy");
    await heading("Sản phẩm");
    await click("Thêm sản phẩm");
    await fill("Mã sản phẩm", "SP-BR");
    await fill("Tên sản phẩm", "Trầu bà thử");
    await fill("Loại sản phẩm", "Cây nội thất");
    await fill("Đơn vị tính", "Chậu");
    await fill("Giá bán", "150000.25");
    await fill("Mô tả", "Lá hình tim");
    await label("Hình ảnh").setInputFiles({
      name: "anh.png",
      mimeType: "image/png",
      buffer: Buffer.from(
        "iVBORw0KGgoAAAANSUhEUgAAAAwAAAAMCAIAAADZF8uwAAAAFklEQVR4nGOUjHJjIASYCKoYVTQAigBV2ADRIud19gAAAABJRU5ErkJggg==",
        "base64",
      ),
    });
    await click("Thêm kích cỡ");
    await fill("Kích cỡ", "M");
    await click("Lưu");
    await heading("Sản phẩm");
    await click("Xem");
    await heading("Thông tin sản phẩm");
    await click("Sửa sản phẩm");
    assert.equal(await label("Hình ảnh").count(), 0);
    assert.equal(await label("Ngưỡng cảnh báo").count(), 0);
    await fill("Tên sản phẩm", "Tên hủy");
    await click("Hủy");
    await heading("Sản phẩm");
    await msg("Trầu bà thử");
    await click("Xem");
    await click("Sửa sản phẩm");
    await fill("Tên sản phẩm", "Trầu bà quầy");
    await click("Lưu");
    await heading("Sản phẩm");
    await click("Xem");
    await heading("Thông tin sản phẩm");
    await msg("Lá hình tim");
    await page
      .getByRole("img", {
        name: "Trầu bà quầy",
      })
      .waitFor();
    await click("Ẩn sản phẩm");
    await click("Hủy");
    await msg("Đang hiển thị");
    await click("Ẩn sản phẩm");
    await click("Xác nhận");
    await msg("Đã ẩn");
    await click("Xem");
    await click("Hiển thị lại");
    await click("Xác nhận");
    await msg("Đang hiển thị");
    await nav("Sản phẩm");
    await msg("Trầu bà quầy");
    await capture("san-pham-1440x900.png");
    await fill("Tên sản phẩm", "vắng mặt");
    await click("Tìm kiếm");
    await msg("Không có kết quả phù hợp.");
    await nav("Nhân viên");
    await click("Thêm nhân viên");
    await fill("Họ tên", "Hồ sơ hủy");
    await click("Hủy");
    await heading("Nhân viên");
    await msg("Nhân viên kiểm thử");
    await click("Xem");
    await click("Sửa hồ sơ");
    await fill("Chức vụ", "Thu ngân");
    await click("Lưu");
    await msg("Thu ngân");
    await click("Xem");
    await click("Kích hoạt lại");
    await msg("Trạng thái đã chọn trùng trạng thái hiện tại.");
    await click("Vô hiệu hóa");
    await click("Hủy");
    await msg("Đang hoạt động");
    await nav("Khách hàng");
    await click("Thêm khách hàng");
    await fill("Họ tên", "Khách mới");
    await fill("Số điện thoại", "09033");
    await fill("Địa chỉ", "Quận 6");
    await click("Lưu");
    await msg("Đã lưu hồ sơ khách hàng.");
    await fill("Tìm khách hàng", "09033");
    await click("Tìm kiếm");
    await page
      .getByRole("row", {
        name: /KH001/,
      })
      .waitFor({
        state: "hidden",
      });
    await page
      .getByRole("row", {
        name: /KH002/,
      })
      .getByRole("button", {
        name: "Xem",
      })
      .click();
    await click("Cập nhật");
    await fill("Địa chỉ", "Địa chỉ hủy");
    await click("Hủy");
    await heading("Khách hàng");
    await page.getByRole("row", { name: /KH002/ }).getByRole("button", { name: "Xem" }).click();
    await msg("Quận 6");
    await click("Cập nhật");
    await fill("Địa chỉ", "Quận 8");
    await click("Lưu");
    await msg("Quận 8");
    await nav("Nhập hàng");
    await click("Lập phiếu nhập");
    assert(await label("Kích cỡ").isDisabled());
    assert(await btn("Thêm dòng").isDisabled());
    await label("Sản phẩm").selectOption("SP-BR");
    assert(await label("Kích cỡ").isEnabled());
    await fill("Số lượng", "11");
    await click("Hủy");
    await heading("Nhập hàng");
    await click("Lập phiếu nhập");
    await label("Sản phẩm").selectOption("SP-BR");
    await fill("Số lượng", "17");
    await fill("Đơn giá nhập", "10.25");
    await click("Thêm dòng");
    await capture("phieu-nhap-1440x900.png");
    await click("Lưu phiếu");
    await heading("Chi tiết phiếu nhập");
    await click("Xác nhận nhập hàng");
    await click("Hủy");
    await msg("Chờ xác nhận");
    await click("Xác nhận nhập hàng");
    await click("Xác nhận");
    await msg("Đã xác nhận");
    await nav("Nhập hàng");
    await click("Lập phiếu nhập");
    await label("Sản phẩm").selectOption("SP-BR");
    await fill("Số lượng", "1");
    await fill("Đơn giá nhập", "20");
    await click("Thêm dòng");
    await click("Lưu phiếu");
    await click("Hủy phiếu nhập");
    await click("Hủy");
    await msg("Chờ xác nhận");
    await click("Hủy phiếu nhập");
    await click("Xác nhận");
    await msg("Hủy phiếu nhập thành công.");
    await nav("Tồn kho");
    await click("Điều chỉnh");
    await fill("Số lượng thực tế", "12");
    await click("Hủy");
    await page.getByRole("cell", { name: "17", exact: true }).waitFor();
    await click("Điều chỉnh");
    await fill("Số lượng thực tế", "16");
    await fill("Lý do điều chỉnh", "Kiểm kê");
    await click("Lưu");
    await msg("Điều chỉnh tồn kho thành công.");
    await capture("ton-kho-1440x900.png");
    await page
      .getByRole("cell", {
        name: "16",
        exact: true,
      })
      .waitFor();
    await nav("Thống kê và báo cáo");
    await click("Tồn kho");
    await msg("Không có mặt hàng cần cảnh báo.");
    await nav("Khách hàng");
    await fill("Tìm khách hàng", "KH001");
    await click("Tìm kiếm");
    await page
      .getByRole("row", {
        name: /KH002/,
      })
      .waitFor({
        state: "hidden",
      });
    await page
      .getByRole("row", {
        name: /KH001/,
      })
      .getByRole("button", {
        name: "Xem",
      })
      .click();
    await click("Xem lịch sử mua");
    await msg("Khách hàng chưa có đơn đã thanh toán.");
    await logout();
    await page.setViewportSize({
      width: 1366,
      height: 768,
    });
    await login("nhanvien.test");
    assert.equal(
      await page
        .getByRole("link", {
          name: "Tồn kho",
          exact: true,
        })
        .count(),
      0,
    );
    await nav("Bán hàng và đơn hàng");
    await click("Lập đơn hàng");
    await click("Hủy");
    await heading("Bán hàng và đơn hàng");
    await click("Lập đơn hàng");
    await click("Chọn khách hàng");
    await page.getByRole("dialog").getByLabel("Tìm khách hàng").fill("vắng mặt");
    await click("Tìm kiếm");
    await msg("Không tìm thấy khách hàng phù hợp.");
    await click("Thêm khách hàng mới");
    await fill("Họ tên", "Hủy từ POS");
    await page
      .getByRole("dialog")
      .getByRole("button", {
        name: "Hủy",
        exact: true,
      })
      .click();
    await msg("Chưa chọn khách hàng.");
    await click("Chọn khách hàng");
    await label("Khách hàng").selectOption("1");
    await click("Chọn");
    for (const qty of ["1", "2"]) {
      await page
        .getByRole("button", {
          name: /SP-BR.*Trầu bà/,
        })
        .click();
      await fill("Số lượng", qty);
      await click("Thêm dòng");
    }
    await msg("KH001 · Khách thử");
    await capture("pos-1366x768.png");
    for (const width of [320, 390, 900]) {
      await page.setViewportSize({ width, height: 768 });
      await fit();
      const remove = btn("Bỏ");
      await remove.scrollIntoViewIfNeeded();
      const bounds = await remove.boundingBox();
      assert(bounds && bounds.x >= 0 && bounds.x + bounds.width <= width);
      assert.equal(await page.locator(".draft-total strong").innerText(), "450.000,75 ₫");
    }
    await page.setViewportSize({ width: 1366, height: 768 });
    assert.equal(
      await page
        .getByRole("cell", {
          name: "3",
          exact: true,
        })
        .count(),
      1,
    );
    await click("Lưu đơn");
    await heading("Chi tiết đơn hàng");
    await click("Xác nhận thanh toán");
    await page.getByRole("dialog").getByRole("button", { name: "Hủy", exact: true }).click();
    await msg("Chờ thanh toán");
    await click("Xác nhận thanh toán");
    await label("Phương thức").selectOption("ChuyenKhoan");
    await fill("Số tiền nhận", "500000");
    await page
      .getByRole("dialog")
      .getByRole("button", {
        name: "Xác nhận thanh toán",
      })
      .click();
    await msg("Vui lòng xác nhận đã nhận tiền.");
    assert.equal(await label("Phương thức").inputValue(), "ChuyenKhoan");
    assert.equal(await label("Số tiền nhận").inputValue(), "500000");
    await capture("thanh-toan-1366x768.png");
    await label("Tôi xác nhận đã nhận tiền").check();
    await page
      .getByRole("dialog")
      .getByRole("button", {
        name: "Xác nhận thanh toán",
      })
      .click();
    await msg("Thanh toán thành công.");
    await nav("Khách hàng");
    await fill("Tìm khách hàng", "KH001");
    await click("Tìm kiếm");
    await page
      .getByRole("row", {
        name: /KH002/,
      })
      .waitFor({
        state: "hidden",
      });
    await page
      .getByRole("row", {
        name: /KH001/,
      })
      .getByRole("button", {
        name: "Xem",
      })
      .click();
    await click("Xem lịch sử mua");
    await click("Xem đơn");
    await msg("Đã thanh toán");
    await nav("Bán hàng và đơn hàng");
    await click("Lập đơn hàng");
    await click("Chọn khách hàng");
    await label("Khách hàng").selectOption("1");
    await click("Chọn");
    await page
      .getByRole("button", {
        name: /SP-BR.*Trầu bà/,
      })
      .click();
    await click("Thêm dòng");
    await click("Lưu đơn");
    await click("Hủy đơn hàng");
    await click("Hủy");
    await msg("Chờ thanh toán");
    await click("Hủy đơn hàng");
    await click("Xác nhận");
    await msg("Hủy đơn hàng thành công.");
    await logout();
    await login("quanly.test");
    await nav("Thống kê và báo cáo");
    for (const title of ["Doanh thu", "Sản phẩm bán ra", "Khách mua nhiều"]) {
      await click(title);
      await click("Hủy");
      await heading("Thống kê và báo cáo");
      await click(title);
      await fill("Từ ngày thanh toán", "2000-01-01");
      await fill("Đến ngày thanh toán", "2099-01-01");
      await click("Xem thống kê");
      await page.getByRole("table").waitFor();
      if (title === "Sản phẩm bán ra") {
        await label("Thứ tự số lượng").selectOption("false");
        await msg("Trầu bà quầy");
      }
    }
    await page.setViewportSize({
      width: 390,
      height: 844,
    });
    await nav("Sản phẩm");
    await msg("Trầu bà quầy");
    await fit();
    assert.deepEqual(errors, []);
    console.log(
      "PASS browser: 1440x900, 1366x768, 390x844; two roles; product/receipt/stock/POS/payment/history/report; six screenshots.",
    );
  } catch (e) {
    console.error(
      "PAGE:",
      await page
        .locator("body")
        .innerText()
        .catch(() => ""),
      errors,
    );
    throw e;
  } finally {
    await browser.close();
    py.stdin.end();
  }
})().catch((e) => {
  console.error(e);
  py.stdin.end();
  process.exitCode = 1;
});
