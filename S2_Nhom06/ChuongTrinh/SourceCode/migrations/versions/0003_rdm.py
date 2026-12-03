"""Chuẩn hóa hai cột JSON và bảo toàn các khóa, giá lịch sử, thứ tự dòng."""

import json
import sqlite3
from decimal import Decimal
from itertools import groupby
from pathlib import Path

from alembic import op

revision = "0003_rdm"
down_revision = "0002_business_models"
branch_labels = None
depends_on = None
TABLES = (
    (
        "employees",
        "NhanVien",
        {
            "id": "maNhanVien",
            "full_name": "hoTen",
            "phone": "soDienThoai",
            "email": "email",
            "position": "chucVu",
            "hired_on": "ngayVaoLam",
        },
    ),
    (
        "accounts",
        "TaiKhoan",
        {
            "id": "maTaiKhoan",
            "employee_id": "maNhanVien",
            "username": "tenDangNhap",
            "password_hash": "matKhau",
            "role": "vaiTro",
            "status": "trangThai",
        },
    ),
    (
        "customers",
        "KhachHang",
        {
            "id": "maKhachHang",
            "full_name": "hoTen",
            "phone": "soDienThoai",
            "address": "diaChi",
        },
    ),
    (
        "products",
        "SanPham",
        {
            "code": "maSanPham",
            "name": "tenSanPham",
            "category": "loaiSanPham",
            "unit": "donViTinh",
            "price": "giaBan",
            "description": "moTa",
            "image_url": "hinhAnh",
            "is_visible": "hienThi",
            "low_stock_threshold": "nguongCanhBao",
        },
    ),
    (
        "goods_receipts",
        "PhieuNhap",
        {
            "id": "maPhieuNhap",
            "creator_id": "maNguoiLap",
            "created_at": "ngayLap",
            "status": "trangThai",
            "total_amount": "tongGiaTri",
            "confirmed_by_id": "maNguoiXacNhan",
            "confirmed_at": "thoiDiemXacNhan",
        },
    ),
    (
        "orders",
        "DonHang",
        {
            "id": "maDonHang",
            "customer_id": "maKhachHang",
            "creator_id": "maNguoiLap",
            "created_at": "thoiDiemLap",
            "status": "trangThai",
            "total_amount": "tongTien",
            "payment_method": "phuongThucThanhToan",
            "amount_received": "soTienNhan",
            "paid_by_id": "maNguoiThanhToan",
            "paid_at": "thoiDiemThanhToan",
            "cancelled_by_id": "maNguoiHuy",
            "cancelled_at": "thoiDiemHuy",
        },
    ),
    (
        "order_items",
        "ChiTietDonHang",
        {
            "order_id": "maDonHang",
            "product_code": "maSanPham",
            "size": "kichCo",
            "quantity": "soLuong",
            "unit_price": "donGiaBan",
            "line_total": "thanhTien",
        },
    ),
    (
        "stock_movements",
        "LichSuTonKho",
        {
            "id": "maBienDong",
            "product_code": "maSanPham",
            "size": "kichCo",
            "movement_type": "loaiBienDong",
            "quantity_before": "soLuongTruoc",
            "quantity_after": "soLuongSau",
            "reason": "lyDo",
            "performed_by_id": "maNguoiThucHien",
            "performed_at": "thoiDiem",
            "receipt_id": "maPhieuNhap",
            "order_id": "maDonHang",
        },
    ),
)
MONEY = {"price", "total_amount", "amount_received", "unit_price", "line_total"}
DDL = Path(__file__).resolve().parents[1] / "ddl"


def _create(conn, filename):
    source = (DDL / filename).read_text(encoding="utf-8")
    statement = ""
    for line in source.splitlines(True):
        statement += line
        if sqlite3.complete_statement(statement):
            conn.exec_driver_sql(statement.strip())
            statement = ""
    if statement.strip():
        raise ValueError("DDL chưa hoàn chỉnh")


def _money(value, to_rdm):
    if value is None:
        return None
    amount = Decimal(str(value))
    if to_rdm:
        if (
            not amount.is_finite()
            or not 0 <= amount < 10**16
            or amount != amount.quantize(Decimal(".01"))
        ):
            raise ValueError("Giá cũ không biểu diễn được theo RDM.")
        return int(amount * 100)
    result = amount.scaleb(-2)
    if result >= 10**12:
        raise ValueError("Giá vượt dung lượng NUMERIC(14,2) của bản cũ.")
    return str(result)


def _rows(conn, table):
    return conn.exec_driver_sql('SELECT * FROM "' + table + '"').mappings()


def _insert(conn, table, values):
    cols = ", ".join('"' + k + '"' for k in values)
    marks = ", ".join("?" for _ in values)
    conn.exec_driver_sql(f'INSERT INTO "{table}" ({cols}) VALUES ({marks})', tuple(values.values()))


def _integer(value, minimum):
    if type(value) is not int or value < minimum:
        raise ValueError("Số lượng cũ không hợp lệ.")
    return value


def _check_totals(conn, header, items, key, price, total):
    rows = conn.exec_driver_sql(
        f'SELECT h."{key}", h."{total}", l.soLuong, l."{price}", l.thanhTien '
        f'FROM "{header}" h LEFT JOIN "{items}" l ON h."{key}"=l."{key}" ORDER BY h."{key}"'
    )
    for (doc_id, expected), group in groupby(rows, key=lambda row: (row[0], row[1])):
        calculated = 0
        for _, _, quantity, unit_price, line_total in group:
            if quantity is None:
                continue
            if line_total != quantity * unit_price:
                raise ValueError(
                    f"Thành tiền dòng của {header} {doc_id} không khớp giá và số lượng."
                )
            calculated += line_total
        if calculated != expected:
            raise ValueError(f"Tổng tiền của {header} {doc_id} không khớp các dòng đã lưu.")


def upgrade():
    conn = op.get_bind()
    _create(conn, "0003_rdm.sql")
    for old, new, fields in TABLES:
        for row in _rows(conn, old):
            _insert(
                conn,
                new,
                {c: _money(row[k], True) if k in MONEY else row[k] for k, c in fields.items()},
            )
            if old == "products":
                sizes = json.loads(row["stock_by_size"])
                if not isinstance(sizes, dict):
                    raise ValueError("Tồn cũ phải là một map.")
                for size, stock in sizes.items():
                    _insert(
                        conn,
                        "SanPhamKichCo",
                        dict(maSanPham=row["code"], kichCo=size, soLuongTon=_integer(stock, 0)),
                    )
            elif old == "goods_receipts":
                lines = json.loads(row["lines"])
                if not isinstance(lines, list):
                    raise ValueError("Dòng nhập cũ phải là một danh sách.")
                for number, line in enumerate(lines, 1):
                    _insert(
                        conn,
                        "ChiTietPhieuNhap",
                        dict(
                            maPhieuNhap=row["id"],
                            soDong=number,
                            maSanPham=line["product_code"],
                            kichCo=line["size"],
                            soLuong=_integer(line["quantity"], 1),
                            donGiaNhap=_money(line["unit_price"], True),
                            thanhTien=_money(line["line_total"], True),
                        ),
                    )
    _check_totals(conn, "PhieuNhap", "ChiTietPhieuNhap", "maPhieuNhap", "donGiaNhap", "tongGiaTri")
    _check_totals(conn, "DonHang", "ChiTietDonHang", "maDonHang", "donGiaBan", "tongTien")
    if conn.exec_driver_sql("PRAGMA foreign_key_check").fetchone():
        raise ValueError("Dữ liệu cũ có tham chiếu thiếu.")
    for old, _, _ in reversed(TABLES):
        op.drop_table(old)


def downgrade():
    conn = op.get_bind()
    _create(conn, "0002_legacy.sql")
    for old, new, fields in TABLES:
        for row in _rows(conn, new):
            record = {k: _money(row[c], False) if k in MONEY else row[c] for k, c in fields.items()}
            if old == "accounts" and len(record["username"]) > 64:
                raise ValueError("Tên đăng nhập vượt độ dài của schema cũ.")
            if old == "products":
                sizes = conn.exec_driver_sql(
                    "SELECT kichCo,soLuongTon FROM SanPhamKichCo WHERE maSanPham=?",
                    (record["code"],),
                )
                record["stock_by_size"] = json.dumps(dict(sizes.all()), ensure_ascii=False)
            elif old == "goods_receipts":
                lines = (
                    conn.exec_driver_sql(
                        "SELECT * FROM ChiTietPhieuNhap WHERE maPhieuNhap=? ORDER BY soDong",
                        (record["id"],),
                    )
                    .mappings()
                    .all()
                )
                if any(line["soDong"] != n for n, line in enumerate(lines, 1)):
                    raise ValueError("Bản cũ không bảo toàn được số dòng nhập gián đoạn.")
                record["lines"] = json.dumps(
                    [
                        dict(
                            product_code=line["maSanPham"],
                            size=line["kichCo"],
                            quantity=line["soLuong"],
                            unit_price=_money(line["donGiaNhap"], False),
                            line_total=_money(line["thanhTien"], False),
                        )
                        for line in lines
                    ],
                    ensure_ascii=False,
                )
            _insert(conn, old, record)
    for table in [
        "LichSuTonKho",
        "ChiTietDonHang",
        "ChiTietPhieuNhap",
        "DonHang",
        "PhieuNhap",
        "SanPhamKichCo",
        "SanPham",
        "TaiKhoan",
        "KhachHang",
        "NhanVien",
    ]:
        op.drop_table(table)
