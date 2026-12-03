"""So sánh danh mục RDM, SQL khôi phục và nâng/hạ cấp có dữ liệu."""

import json
import sqlite3
from contextlib import closing, contextmanager
from decimal import Decimal
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import inspect

from ooad.core.database import build_engine

ROOT = Path(__file__).resolve().parents[2]
CONTRACT = json.loads(
    (ROOT.parents[2] / "outputs/claude_handoff/sources/HopDong_RDM.json").read_text(
        encoding="utf-8-sig"
    )
)


@contextmanager
def connected(path):
    with closing(sqlite3.connect(path)) as db, db:
        yield db


def setup_db(tmp_path, monkeypatch):
    path = tmp_path / "migration.db"
    url = f"sqlite:///{path.as_posix()}"
    monkeypatch.setenv("OOAD_DATABASE_URL", url)
    return path, Config(str(ROOT / "alembic.ini")), url


def test_rdm_contract(tmp_path, monkeypatch):
    path, cfg, url = setup_db(tmp_path, monkeypatch)
    command.upgrade(cfg, "head")
    command.upgrade(cfg, "head")
    command.check(cfg)
    db = build_engine(url)
    ins = inspect(db)
    assert set(ins.get_table_names()) == set(CONTRACT) | {"alembic_version"}
    for table, spec in CONTRACT.items():
        cols = {c["name"]: c for c in ins.get_columns(table)}
        expected = spec["columns"]
        assert set(cols) == {c["name"] for c in expected}
        assert ins.get_pk_constraint(table)["constrained_columns"] == [
            c["name"] for c in expected if "PK" in c["key_marks"]
        ]
        for c in expected:
            col = cols[c["name"]]
            typ = (
                c["sql_type"].split()[0].replace("INT", "INTEGER")
                if c["sql_type"].startswith("INT")
                else c["sql_type"].split()[0]
            )
            actual = str(col["type"]).replace(" ", "")
            if (
                typ == "BIGINT"
                and col["primary_key"]
                and len(ins.get_pk_constraint(table)["constrained_columns"]) == 1
            ):
                typ = "INTEGER"
            assert actual == typ, (table, c, actual)
            assert col["nullable"] == ("NULL" in c["sql_type"])
        fk_sets = {
            (tuple(x["constrained_columns"]), x["referred_table"], tuple(x["referred_columns"]))
            for x in ins.get_foreign_keys(table)
        }
        for c in expected:
            if "FK" in c["key_marks"] and c["name"] not in {"maSanPham", "kichCo"}:
                target = {
                    "maPhieuNhap": "PhieuNhap",
                    "maDonHang": "DonHang",
                    "maKhachHang": "KhachHang",
                }.get(c["name"], "NhanVien")
                target_col = {
                    "NhanVien": "maNhanVien",
                    "PhieuNhap": "maPhieuNhap",
                    "DonHang": "maDonHang",
                    "KhachHang": "maKhachHang",
                }[target]
                assert ((c["name"],), target, (target_col,)) in fk_sets
            if "DEFAULT" in c["sql_type"]:
                default = c["sql_type"].split("DEFAULT ")[1].strip("'\u0022")
                assert str(cols[c["name"]]["default"]).strip("'\u0022") == default
        if table == "SanPhamKichCo":
            assert (("maSanPham",), "SanPham", ("maSanPham",)) in fk_sets
        if table in {"ChiTietDonHang", "ChiTietPhieuNhap", "LichSuTonKho"}:
            assert any(
                k["referred_table"] == "SanPhamKichCo"
                and k["constrained_columns"] == ["maSanPham", "kichCo"]
                for k in ins.get_foreign_keys(table)
            )
    assert {tuple(u["column_names"]) for u in ins.get_unique_constraints("TaiKhoan")} == {
        ("maNhanVien",),
        ("tenDangNhap",),
    }
    db.dispose()
    with connected(":memory:") as restored, connected(path) as migrated:
        restored.executescript(
            (ROOT.parent / "Database/S2_Nhom06_DB.sql").read_text(encoding="utf-8")
        )
        for name in CONTRACT:
            assert (
                restored.execute("select sql from sqlite_master where name=?", (name,)).fetchone()
                == migrated.execute(
                    "select sql from sqlite_master where name=?", (name,)
                ).fetchone()
            )
        assert restored.execute("SELECT version_num FROM alembic_version").fetchone() == (
            "0003_rdm",
        )


def legacy(path, cfg):
    command.upgrade(cfg, "0001_products")
    with connected(path) as c:
        c.execute("INSERT INTO products VALUES ('SP','Cây mẫu',123.45,1)")
    command.upgrade(cfg, "0002_business_models")
    with connected(path) as c:
        c.execute("UPDATE products SET stock_by_size=?", ('{"M":17,"S":0}',))
        c.execute(
            "INSERT INTO employees VALUES (2,'Hào','0903','nv@example.test','Kho','2026-01-01')"
        )
        c.execute("INSERT INTO accounts VALUES(4,2,'nv','hash','NhanVien','DangHoatDong')")
        c.execute("INSERT INTO customers VALUES (7,'An','0904','Quận 5')")
        lines = [
            dict(product_code="SP", size="M", quantity=2, unit_price="2.50", line_total="5.00"),
            dict(product_code="SP", size="M", quantity=1, unit_price="1.25", line_total="1.25"),
        ]
        c.execute(
            "INSERT INTO goods_receipts VALUES(8,2,'2026-12-01','ChoXacNhan',6.25,NULL,NULL,?)",
            (json.dumps(lines),),
        )
        c.execute(
            "INSERT INTO orders VALUES(9,7,2,'2026-12-01','DaThanhToan',123.45,"
            "'TienMat',130,2,'2026-12-02',NULL,NULL)"
        )
        c.execute("INSERT INTO order_items VALUES(9,'SP','M',1,123.45,123.45)")
        c.execute(
            "INSERT INTO stock_movements VALUES(10,'SP','M','BAN',18,17,NULL,2,'2026-12-02',NULL,9)"
        )


def test_upgrade_preserves_json_snapshots_and_downgrade(tmp_path, monkeypatch):
    path, cfg, url = setup_db(tmp_path, monkeypatch)
    legacy(path, cfg)
    command.upgrade(cfg, "head")
    with connected(path) as c:
        assert c.execute(
            "select kichCo,soLuongTon from SanPhamKichCo order by kichCo"
        ).fetchall() == [("M", 17), ("S", 0)]
        assert c.execute(
            "select soDong,donGiaNhap,thanhTien from ChiTietPhieuNhap order by soDong"
        ).fetchall() == [(1, 250, 500), (2, 125, 125)]
        assert c.execute("select maDonHang,donGiaBan from ChiTietDonHang").fetchone() == (9, 12345)
        assert c.execute(
            "select maBienDong,maNguoiThucHien,maDonHang from LichSuTonKho"
        ).fetchone() == (10, 2, 9)
        assert not c.execute("pragma foreign_key_check").fetchall()
    command.downgrade(cfg, "0002_business_models")
    with connected(path) as c:
        assert json.loads(c.execute("select stock_by_size from products").fetchone()[0]) == {
            "M": 17,
            "S": 0,
        }
        assert [
            Decimal(x["unit_price"])
            for x in json.loads(c.execute("select lines from goods_receipts").fetchone()[0])
        ] == [Decimal("2.50"), Decimal("1.25")]
    command.upgrade(cfg, "head")
    command.check(cfg)


def test_invalid_legacy_rolls_back_without_partial_tables(tmp_path, monkeypatch):
    path, cfg, url = setup_db(tmp_path, monkeypatch)
    legacy(path, cfg)
    with connected(path) as c:
        c.execute("UPDATE products SET stock_by_size='{}'")
    with pytest.raises(Exception, match="FOREIGN KEY"):
        command.upgrade(cfg, "head")
    with connected(path) as c:
        assert c.execute("SELECT version_num FROM alembic_version").fetchone() == (
            "0002_business_models",
        )
        assert c.execute("SELECT count(*) FROM goods_receipts").fetchone() == (1,)
        assert not c.execute("SELECT 1 FROM sqlite_master WHERE name='SanPham'").fetchone()


def test_mismatched_legacy_document_total_is_reported(tmp_path, monkeypatch):
    path, cfg, _ = setup_db(tmp_path, monkeypatch)
    legacy(path, cfg)
    with connected(path) as db:
        db.execute("UPDATE orders SET total_amount=130")
    with pytest.raises(ValueError, match="Tổng tiền"):
        command.upgrade(cfg, "head")
    with connected(path) as db:
        assert db.execute("SELECT total_amount FROM orders").fetchone() == (130,)
        assert db.execute("SELECT version_num FROM alembic_version").fetchone() == (
            "0002_business_models",
        )


def test_downgrade_refuses_to_erase_receipt_line_number(tmp_path, monkeypatch):
    path, cfg, _ = setup_db(tmp_path, monkeypatch)
    legacy(path, cfg)
    command.upgrade(cfg, "head")
    with connected(path) as db:
        db.execute("UPDATE ChiTietPhieuNhap SET soDong=4 WHERE soDong=2")
    with pytest.raises(ValueError, match="số dòng"):
        command.downgrade(cfg, "0002_business_models")
    with connected(path) as db:
        assert db.execute("SELECT soDong FROM ChiTietPhieuNhap ORDER BY soDong").fetchall() == [
            (1,),
            (4,),
        ]
        assert db.execute("SELECT version_num FROM alembic_version").fetchone() == ("0003_rdm",)
