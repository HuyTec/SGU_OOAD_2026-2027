"use strict";

const productForm = document.querySelector("#product-form");
if (productForm) {
  productForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const button = productForm.querySelector("button");
    const message = document.querySelector("#form-message");
    const data = new FormData(productForm);
    button.disabled = true;
    message.textContent = "Đang lưu…";
    try {
      const response = await fetch("/api/v1/products", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ code: data.get("code"), name: data.get("name"), price: data.get("price") }),
      });
      const result = await response.json();
      if (response.ok) {
        window.location.reload();
        return;
      }
      message.textContent = result.error?.message ?? "Dữ liệu chưa hợp lệ. Kiểm tra mã, tên và giá bán.";
    } catch {
      message.textContent = "Không thể kết nối tới máy chủ. Vui lòng thử lại.";
    } finally {
      button.disabled = false;
    }
  });
}
