"""Kết quả mong đợi từ đặc tả và các nhánh UC1–UC8."""

import base64
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from decimal import Decimal
from io import BytesIO
from threading import Barrier

from PIL import Image
from sqlalchemy import func, select, text

from ooad.models import (
    AccountModel,
    EmployeeModel,
    OrderModel,
    ProductSizeModel,
    StockMovementModel,
)

API = "/api/v1"


def post(client, path, **data):
    return client.post(API + path, json=data)


def get(client, path):
    return client.get(API + path)


def create_catalog(client):
    for code in ["SP-A", "SP-B"]:
        assert (
            post(
                client,
                "/products",
                code=code,
                name="Cây " + code,
                category="Cây nội thất",
                unit="Chậu",
                price="15.55",
                sizes=["M", "L"],
            ).status_code
            == 201
        )


def line(code="SP-A", qty=1, size="M"):
    return {"product_code": code, "size": size, "quantity": qty}


def receipt(client, *entries):
    return post(client, "/receipts", lines=[{**x, "unit_price": "3.25"} for x in entries])


def customer(client):
    return post(client, "/customers", full_name="An", phone="0901", address="Huế").json()["id"]


def order(staff, cid, *entries):
    return post(staff, "/orders", customer_id=cid, lines=list(entries))


def pay(staff, id, method="TienMat", cash="999", ok=True):
    return post(staff, f"/orders/{id}/pay", method=method, received=cash, confirmed=ok)


def stock(session, code="SP-A", size="M"):
    session.expire_all()
    return session.get(ProductSizeModel, (code, size)).quantity


def count_movement(session, kind):
    return session.scalar(
        select(func.count())
        .select_from(StockMovementModel)
        .where(StockMovementModel.movement_type == kind)
    )


def test_login_roles_and_session_lifecycle(anonymous):
    assert get(anonymous, "/products").status_code == 401
    assert anonymous.get("/").url.path == "/login"
    assert post(anonymous, "/login", username="manager", password="wrong").status_code == 401
    assert (
        post(anonymous, "/login", username="manager", password="test-password").status_code == 200
    )
    info = get(anonymous, "/me").json()
    assert info["role"] == "QuanLy" and "password_hash" not in info
    assert (
        "HttpOnly"
        in post(anonymous, "/login", username="manager", password="test-password").headers[
            "set-cookie"
        ]
    )
    assert (
        post(anonymous, "/logout").status_code == 204 and get(anonymous, "/me").status_code == 401
    )


def test_staff_creation_edit_filters_and_disable(client, staff, session):
    rows = get(client, "/employees").json()
    assert len(rows) == 1
    emp = rows[0]
    ident = emp["id"]
    path = f"/employees/{ident}"
    profile = emp["profile"]
    assert get(client, "/employees?q=NV002").json() == rows
    assert get(client, "/employees?q=không-khớp").json() == []
    assert client.put(API + path, json=profile).status_code == 409
    assert client.put(API + path, json={**profile, "role": "QuanLy"}).status_code == 422
    assert (
        client.put(API + path, json={**profile, "position": "Quản lý"}).json()["profile"][
            "position"
        ]
        == "Quản lý"
    )
    assert get(staff, "/me").json()["role"] == "NhanVien"
    before = session.scalar(select(func.count()).select_from(EmployeeModel))
    dup = post(client, "/employees", **profile, username="worker", password="other")
    assert dup.status_code == 409
    assert session.scalar(select(func.count()).select_from(EmployeeModel)) == before
    assert client.put(API + path + "/status", json={"status": "DangHoatDong"}).status_code == 409
    assert client.put(API + "/employees/1/status", json={"status": "VoHieuHoa"}).status_code == 404
    assert client.put(API + path + "/status", json={"status": "VoHieuHoa"}).status_code == 200
    assert get(staff, "/products").status_code == 401
    assert post(staff, "/login", username="worker", password="worker-pass").status_code == 403
    assert (
        get(client, "/employees").json() == []
        and len(get(client, "/employees?all_states=true").json()) == 1
    )
    assert client.put(API + path + "/status", json={"status": "DangHoatDong"}).status_code == 200
    assert get(staff, "/me").status_code == 401
    hash_value = session.scalar(
        select(AccountModel.password_hash).where(AccountModel.username == "worker")
    )
    assert hash_value.startswith("pbkdf2_sha256$") and "worker-pass" not in hash_value


def test_server_permissions_for_every_write_role(client, staff):
    for path in [
        "/employees",
        "/inventory",
        "/reports/revenue",
        "/reports/sales",
        "/reports/inventory",
        "/reports/customers",
    ]:
        assert get(staff, path).status_code == 403
    assert staff.get("/ui/inventory").status_code == 403
    for method, path, payload in [
        ("POST", "/products", dict(code="X", name="Y", price="1")),
        ("PATCH", "/products/X", dict(name="Khác")),
        ("PUT", "/products/visibility?code=X", dict(visible=False)),
        ("PUT", "/customers/1", dict(full_name="Khác")),
        ("PUT", "/employees/2/status", dict(status="VoHieuHoa")),
        ("POST", "/receipts", dict(lines=[{**line(), "unit_price": "1"}])),
        ("POST", "/receipts/1/confirm", {}),
        ("POST", "/receipts/1/cancel", {}),
        ("POST", "/inventory/adjust", dict(product_code="X", size="M", actual=1, reason="Kiểm kê")),
    ]:
        assert staff.request(method, API + path, json=payload).status_code == 403, path
    assert order(client, 1, line()).status_code == 403 and pay(client, 1).status_code == 403
    assert (
        post(
            staff, "/orders", customer_id=1, lines=[line()], creator_id=1, total_amount="0"
        ).status_code
        == 422
    )
    assert get(staff, "/receipts").status_code == 200


def test_product_roundtrip_partial_edit_visibility_and_sizes(client, staff, session):
    data = dict(
        code="Mã/cây",
        name="Trầu bà",
        category="Xanh",
        unit="Chậu",
        description="Lá tim",
        image_url="/static/plant.png",
        low_stock_threshold=3,
        price="9999999999999999.99",
        sizes=["S", "M"],
    )
    r = post(client, "/products", **data)
    assert r.status_code == 201
    path = r.headers["location"]
    d = client.get(path).json()
    assert d["stock_by_size"] == {"M": 0, "S": 0} and d["price"] == data["price"]
    assert client.patch(path, json={"name": "Tên mới"}).json() == {**d, "name": "Tên mới"}
    assert client.patch(path, json={"sizes": ["M", "L"]}).json()["stock_by_size"] == {
        "M": 0,
        "L": 0,
    }
    assert (
        post(
            client,
            "/inventory/adjust",
            product_code=data["code"],
            size="L",
            actual=1,
            reason="Kiểm kê",
        ).status_code
        == 200
    )
    assert client.patch(path, json={"sizes": ["M"]}).status_code == 409
    assert (
        post(
            client,
            "/inventory/adjust",
            product_code=data["code"],
            size="L",
            actual=0,
            reason="Kiểm kê lại",
        ).status_code
        == 200
    )
    assert client.patch(path, json={"sizes": ["M"]}).status_code == 409
    assert (
        client.put(
            API + "/products/visibility", params={"code": data["code"]}, json={"visible": False}
        ).status_code
        == 200
    )
    assert (
        get(staff, "/products?visible=true").json() == []
        and get(client, "/inventory").json()[0]["is_visible"] is False
    )
    assert client.put(
        API + "/products/visibility", params={"code": data["code"]}, json={"visible": True}
    ).json()["is_visible"]


def test_customer_duplicates_search_and_history(client, staff):
    cid = customer(staff)
    same = dict(full_name="An", phone="0901", address="Huế")
    assert post(client, "/customers", **same).status_code == 409
    other = post(client, "/customers", **{**same, "address": "Đà Lạt"})
    assert other.status_code == 201
    assert client.put(API + f"/customers/{cid}", json=same).status_code == 200
    assert client.put(API + f"/customers/{other.json()['id']}", json=same).status_code == 409
    for key in ["KH001", "An", "0901"]:
        assert get(staff, "/customers?q=" + key).json()[0]["id"] == cid
    assert get(staff, f"/customers/{cid}/history").json() == []
    create_catalog(client)
    order(staff, cid, line())
    assert get(staff, f"/customers/{cid}/history").json() == []


def test_receipt_rows_confirm_once_cancel_and_query(client, staff, session):
    create_catalog(client)
    for rows in [[], [line(qty=0)], [line(qty=1.2)], [line(size="XL")]]:
        assert receipt(client, *rows).status_code in {404, 422}
    assert post(client, "/receipts", lines=[{**line(), "unit_price": "0"}]).status_code == 422
    d = receipt(client, line(qty=2), line(qty=3)).json()
    id = d["id"]
    assert len(d["lines"]) == 2 and d["total_amount"] == "16.25" and stock(session) == 0
    assert get(staff, f"/receipts?id={id}&status=ChoXacNhan").json()[0]["id"] == id
    assert post(client, f"/receipts/{id}/confirm").json()["confirmed_by_id"] == 1
    assert stock(session) == 5 and count_movement(session, "NHAP") == 2
    assert (
        post(client, f"/receipts/{id}/confirm").status_code == 409
        and post(client, f"/receipts/{id}/cancel").status_code == 409
    )
    second = receipt(client, line()).json()["id"]
    assert post(client, f"/receipts/{second}/cancel").json()["lines"][0]["quantity"] == 1
    assert stock(session) == 5 and get(staff, "/receipts").json()[0]["id"] == second


def test_payment_all_lines_atomic_price_snapshot_and_cancel(client, staff, session):
    create_catalog(client)
    cid = customer(client)
    first = receipt(client, line(qty=10)).json()["id"]
    post(client, f"/receipts/{first}/confirm")
    d = order(staff, cid, line(qty=2), line(qty=1), line("SP-B")).json()
    id = d["id"]
    assert d["total_amount"] == "62.20" and len(d["lines"]) == 2 and stock(session) == 10
    assert client.patch(API + "/products/SP-A", json={"price": "99.95"}).status_code == 200
    for method in ["TienMat", "ChuyenKhoan"]:
        assert pay(staff, id, method, ok=False).status_code == 422
        assert pay(staff, id, method, cash="62.19").status_code == 422
    assert (
        pay(staff, id).status_code == 409
        and stock(session) == 10
        and count_movement(session, "BAN") == 0
    )
    assert get(staff, f"/orders/{id}").json()["status"] == "ChoThanhToan"
    last = receipt(client, line("SP-B")).json()["id"]
    post(client, f"/receipts/{last}/confirm")
    paid = pay(staff, id, "ChuyenKhoan", cash="62.20").json()
    assert (
        paid["status"] == "DaThanhToan"
        and paid["paid_by_id"] == 2
        and paid["payment_method"] == "ChuyenKhoan"
    )
    assert (
        paid["lines"][0]["unit_price"] == "15.55"
        and stock(session) == 7
        and count_movement(session, "BAN") == 2
    )
    assert (
        pay(staff, id).status_code == 409
        and post(client, f"/orders/{id}/cancel").status_code == 409
    )
    next_id = order(staff, cid, line()).json()["id"]
    cancelled = post(client, f"/orders/{next_id}/cancel").json()
    assert (
        cancelled["cancelled_by_id"] == 1
        and cancelled["cancelled_at"]
        and cancelled["lines"]
        and stock(session) == 7
    )
    assert get(staff, f"/orders?customer_id={cid}&status=DaHuy").json()[0]["id"] == next_id
    assert get(staff, "/orders?start=2026-12-05&end=2026-12-04").status_code == 422
    assert [x["id"] for x in get(staff, f"/customers/{cid}/history").json()] == [id]


def test_payment_identifies_every_insufficient_size_before_writing(client, staff, session):
    create_catalog(client)
    cid = customer(client)
    received = receipt(client, line(qty=8)).json()["id"]
    assert post(client, f"/receipts/{received}/confirm").status_code == 200
    sale = order(staff, cid, line(qty=2), line(qty=1, size="L"), line("SP-B", 3)).json()
    result = pay(staff, sale["id"])
    assert result.status_code == 409
    message = result.json()["error"]["message"]
    assert "SP-A / L" in message and "SP-B / M" in message and "SP-A / M" not in message
    assert stock(session) == 8 and count_movement(session, "BAN") == 0
    assert get(staff, f"/orders/{sale['id']}").json()["status"] == "ChoThanhToan"


def test_counting_17_to_16_and_alerts(client, session):
    create_catalog(client)
    params = dict(product_code="SP-A", size="M", reason="Kiểm kê")
    for qty in [17, 16]:
        assert post(client, "/inventory/adjust", **params, actual=qty).json()["quantity"] == qty
    for patch in [dict(actual=16), dict(actual=-1), dict(actual=1.5), dict(actual=15, reason=" ")]:
        assert post(client, "/inventory/adjust", **(params | patch)).status_code in {409, 422}
    assert stock(session) == 16 and count_movement(session, "DIEU_CHINH") == 2
    hist = session.scalars(select(StockMovementModel).order_by(StockMovementModel.id)).all()
    assert [(h.quantity_before, h.quantity_after) for h in hist] == [(0, 17), (17, 16)]
    post(client, "/inventory/adjust", **params, actual=5)
    assert get(client, "/inventory?q=SP-A&status=SapHet").json()[0]["quantity"] == 5
    assert len(get(client, "/inventory?status=HetHang").json()) == 3


def test_concurrent_payments_cannot_sell_twice(client, staff, session):
    create_catalog(client)
    cid = customer(client)
    rid = receipt(client, line(qty=1)).json()["id"]
    post(client, f"/receipts/{rid}/confirm")
    oid = order(staff, cid, line()).json()["id"]
    other = order(staff, cid, line()).json()["id"]
    barrier = Barrier(3)

    def submit(id):
        barrier.wait(timeout=10)
        return pay(staff, id).status_code

    with ThreadPoolExecutor(max_workers=3) as pool:
        codes = list(pool.map(submit, [oid, oid, other]))
    assert sorted(codes) == [200, 409, 409]
    assert stock(session) == 0 and count_movement(session, "BAN") == 1


def test_reports_use_payment_date_and_snapshot(client, staff, session):
    create_catalog(client)
    cid = customer(client)
    second = post(client, "/customers", full_name="Bình", phone="0902", address="Q1").json()["id"]
    for code, n in [("SP-A", 12), ("SP-B", 2)]:
        rid = receipt(client, line(code, n)).json()["id"]
        post(client, f"/receipts/{rid}/confirm")
    ids = []
    for client_id, items in [
        (cid, [line(qty=2), line("SP-B")]),
        (second, [line()]),
        (cid, [line()]),
    ]:
        oid = order(staff, client_id, *items).json()["id"]
        assert pay(staff, oid).status_code == 200
        ids.append(oid)
    order(staff, cid, line())
    ended = order(staff, cid, line()).json()["id"]
    post(client, f"/orders/{ended}/cancel")
    for id, at in zip(
        ids,
        ["2026-12-02T17:00:00", "2026-12-03T16:59:59.999999", "2026-12-03T17:00:00"],
        strict=True,
    ):
        row = session.get(OrderModel, id)
        row.created_at = datetime(2026, 11, 1)
        row.paid_at = datetime.fromisoformat(at)
    session.commit()
    client.patch(API + "/products/SP-A", json={"price": "199.99"})
    client.put(API + "/products/visibility?code=SP-B", json={"visible": False})
    period = "?start=2026-12-03&end=2026-12-03"
    r = get(client, "/reports/revenue" + period).json()
    assert Decimal(r["summary"]["revenue"]) == Decimal("62.20") and r["summary"]["orders"] == 2
    assert len(r["rows"]) == 1 and r["rows"][0]["day"] == "2026-12-03"
    sales = get(client, "/reports/sales" + period).json()
    assert [(x["code"], x["size"], x["quantity"]) for x in sales["rows"]] == [
        ("SP-A", "M", 3),
        ("SP-B", "M", 1),
    ]
    assert (
        get(client, "/reports/sales" + period + "&descending=false").json()["rows"][0]["code"]
        == "SP-B"
    )
    top = get(client, "/reports/customers" + period).json()["rows"]
    assert [x["id"] for x in top] == [cid, second]
    inv = get(client, "/reports/inventory").json()
    assert inv["summary"] == {"ConHang": 1, "SapHet": 1, "HetHang": 2, "quantity": 9}
    assert len(get(staff, f"/customers/{second}/history").json()) == 1
    for kind in ["revenue", "sales", "customers"]:
        assert get(client, "/reports/" + kind + "?start=2026-12-03").status_code == 422
        assert (
            get(client, "/reports/" + kind + "?start=2026-12-05&end=2026-12-04").status_code == 422
        )


def test_empty_reports_and_hidden_product_cannot_be_sold(client, staff):
    assert get(client, "/reports/inventory").json() == {
        "summary": {"ConHang": 0, "SapHet": 0, "HetHang": 0, "quantity": 0},
        "rows": [],
    }
    create_catalog(client)
    cid = customer(client)
    client.put(API + "/products/visibility?code=SP-A", json={"visible": False})
    assert (
        order(staff, cid, line()).status_code == 422
        and order(staff, cid, line(size="XL")).status_code == 422
    )
    assert order(staff, 999, line()).status_code == 404
    assert get(client, "/reports/revenue?start=2000-01-01&end=2000-01-02").json()["rows"] == []


def test_product_picture_preserved_and_rollback(client, staff, tmp_path):
    def png(color):
        buffer = BytesIO()
        Image.new("RGB", (4, 2), color).save(buffer, format="PNG")
        return buffer.getvalue()

    raw = png("green")
    attrs = {"code": "ANH", "name": "Lá", "price": "12.50"}
    saved = post(client, "/products", **attrs, image_data=base64.b64encode(raw).decode())
    assert saved.status_code == 201
    url = saved.json()["image_url"]
    assert staff.get(url).content == raw
    assert staff.get(url).headers["content-type"] == "image/png"
    assert client.patch(API + "/products/ANH", json={"name": "Lá mới"}).json()["image_url"] == url
    assert (
        post(
            client, "/products", **attrs, image_data=base64.b64encode(png("red")).decode()
        ).status_code
        == 409
    )
    assert len(list((tmp_path / "images").iterdir())) == 1
    assert client.patch(API + "/products/ANH", json={"image_data": "YWJj"}).status_code == 422
    assert get(client, "/products/ANH").json()["image_url"] == url
    assert post(staff, "/logout").status_code == 204
    assert staff.get(url).status_code == 401


def test_failed_linked_account_rolls_back_and_can_retry(client, session):
    profile = dict(
        full_name="Dương",
        phone="0901",
        email="d@x.vn",
        position="Bán hàng",
        hired_on="2026-06-01",
        username="retry",
        password="test-pass",
    )
    initial = session.scalar(select(func.count()).select_from(EmployeeModel))
    session.execute(
        text("""CREATE TRIGGER simulated_failure BEFORE INSERT ON TaiKhoan
       BEGIN SELECT RAISE(ABORT, 'test failure'); END""")
    )
    session.commit()
    response = post(client, "/employees", **profile)
    assert response.status_code == 503 and response.json()["error"]["code"] == "DatabaseError"
    assert session.scalar(select(func.count()).select_from(EmployeeModel)) == initial
    assert session.scalar(select(AccountModel).where(AccountModel.username == "retry")) is None
    session.execute(text("DROP TRIGGER simulated_failure"))
    session.commit()
    assert post(client, "/employees", **profile).status_code == 201


def test_failed_stock_log_reverts_entire_receipt(client, session):
    create_catalog(client)
    id = receipt(client, line(qty=3), line("SP-B", qty=5)).json()["id"]
    session.execute(
        text("""CREATE TRIGGER simulated_failure BEFORE INSERT ON LichSuTonKho
       WHEN NEW.maSanPham='SP-B' BEGIN SELECT RAISE(ABORT, 'test failure'); END""")
    )
    session.commit()
    assert post(client, f"/receipts/{id}/confirm").status_code == 503
    assert stock(session) == stock(session, "SP-B") == count_movement(session, "NHAP") == 0
    assert get(client, f"/receipts/{id}").json()["status"] == "ChoXacNhan"
    session.execute(text("DROP TRIGGER simulated_failure"))
    session.commit()
    assert post(client, f"/receipts/{id}/confirm").status_code == 200
    assert (stock(session), stock(session, "SP-B"), count_movement(session, "NHAP")) == (3, 5, 2)


def test_two_receipt_confirmations_update_stock_once(client, session):
    create_catalog(client)
    id = receipt(client, line(qty=8)).json()["id"]
    barrier = Barrier(2)

    def confirm():
        barrier.wait(timeout=10)
        return post(client, f"/receipts/{id}/confirm").status_code

    with ThreadPoolExecutor(2) as pool:
        statuses = [pool.submit(confirm) for _ in range(2)]
        assert sorted(f.result(timeout=15) for f in statuses) == [200, 409]
    assert stock(session) == 8
    assert count_movement(session, "NHAP") == 1


def test_missing_selection_and_empty_source_is_distinct_from_failure(client, staff, session):
    assert get(client, "/inventory/detail?product_code=ghost&size=M").status_code == 404
    assert get(staff, "/inventory/detail?product_code=ghost&size=M").status_code == 403
    assert get(client, "/employees/999999").status_code == 404
    assert get(client, "/receipts/999999").status_code == 404
    assert get(client, "/orders/999999").status_code == 404
    assert get(client, "/customers/999999/history").status_code == 404
    assert get(client, "/employees?q=absent").json() == []
    staff_id = get(staff, "/me").json()["employee_id"]
    assert (
        client.put(API + f"/employees/{staff_id}/status", json={"status": "VoHieuHoa"}).status_code
        == 200
    )
    assert get(client, "/employees").json() == []
    session.execute(text("ALTER TABLE NhanVien RENAME TO simulated_outage"))
    session.commit()
    assert get(client, "/employees?q=NV001").status_code == 503


def test_receipt_detail_keeps_source_line_numbers(client):
    create_catalog(client)
    created = receipt(client, line(qty=2), line(qty=1)).json()
    saved = get(client, f"/receipts/{created['id']}").json()
    assert [(v["line_number"], v["quantity"]) for v in saved["lines"]] == [(1, 2), (2, 1)]


def test_product_filters_combine_and_keep_vietnamese_case(client):
    for code, name, category in [
        ("A1", "Đỗ quyên 10%", "Hoa"),
        ("A2", "Đỗ quyên", "Cây"),
        ("B1", "Trầu bà", "Hoa"),
    ]:
        assert (
            post(
                client, "/products", code=code, name=name, category=category, price="10"
            ).status_code
            == 201
        )

    def search(**fields):
        return [p["code"] for p in client.get(API + "/products", params=fields).json()]

    assert search(code="a", name="đỗ", category="hoa") == ["A1"]
    assert search(name="%") == ["A1"]
    assert search(name="không có") == []
    assert search() == ["A1", "A2", "B1"]


def test_order_list_filters_date_customer_code_and_state(client, staff, session):
    create_catalog(client)
    cid = customer(client)
    first = order(staff, cid, line()).json()["id"]
    other = post(client, "/customers", full_name="Bình").json()["id"]
    second = order(staff, other, line()).json()["id"]
    session.get(OrderModel, first).created_at = datetime(2026, 12, 2, 17)
    session.get(OrderModel, second).created_at = datetime(2026, 12, 3, 17)
    session.commit()
    assert [d["id"] for d in get(client, "/orders").json()] == [second, first]
    chosen = client.get(
        API + "/orders",
        params={
            "start": "2026-12-03",
            "end": "2026-12-03",
            "customer_id": cid,
            "id": first,
            "status": "ChoThanhToan",
        },
    ).json()
    assert [d["id"] for d in chosen] == [first]
    assert get(client, "/orders?start=2026-12-10&end=2026-12-01").status_code == 422
    assert get(staff, "/orders?status=DaHuy").json() == []
