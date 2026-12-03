-- SQLite. Tiền lưu bằng phần trăm đơn vị (100 = 1,00).
PRAGMA foreign_keys=ON;
BEGIN;
CREATE TABLE "KhachHang" (
	"maKhachHang" INTEGER NOT NULL,
	"hoTen" VARCHAR(150) NOT NULL,
	"soDienThoai" VARCHAR(20) NOT NULL,
	"diaChi" VARCHAR(255) NOT NULL,
	PRIMARY KEY ("maKhachHang"),
	CONSTRAINT "ck_KhachHang_hoTen_length" CHECK (length(hoTen) <= 150),
	CONSTRAINT "ck_KhachHang_soDienThoai_length" CHECK (length(soDienThoai) <= 20),
	CONSTRAINT "ck_KhachHang_diaChi_length" CHECK (length(diaChi) <= 255)
);

CREATE TABLE "NhanVien" (
	"maNhanVien" INTEGER NOT NULL,
	"hoTen" VARCHAR(150) NOT NULL,
	"soDienThoai" VARCHAR(20) NOT NULL,
	email VARCHAR(254) NOT NULL,
	"chucVu" VARCHAR(100) NOT NULL,
	"ngayVaoLam" DATE NOT NULL,
	PRIMARY KEY ("maNhanVien"),
	CONSTRAINT "ck_NhanVien_hoTen_length" CHECK (length(hoTen) <= 150),
	CONSTRAINT "ck_NhanVien_soDienThoai_length" CHECK (length(soDienThoai) <= 20),
	CONSTRAINT "ck_NhanVien_email_length" CHECK (length(email) <= 254),
	CONSTRAINT "ck_NhanVien_chucVu_length" CHECK (length(chucVu) <= 100)
);

CREATE TABLE "SanPham" (
	"maSanPham" VARCHAR(30) NOT NULL,
	"tenSanPham" VARCHAR(150) NOT NULL,
	"loaiSanPham" VARCHAR(100) NOT NULL,
	"donViTinh" VARCHAR(30) NOT NULL,
	"giaBan" DECIMAL(18, 2) NOT NULL,
	"moTa" TEXT NOT NULL,
	"hinhAnh" VARCHAR(500) NOT NULL,
	"hienThi" BOOLEAN NOT NULL,
	"nguongCanhBao" INTEGER DEFAULT 5 NOT NULL,
	PRIMARY KEY ("maSanPham"),
	CONSTRAINT "ck_SanPham_maSanPham_length" CHECK (length(maSanPham) <= 30),
	CONSTRAINT "ck_SanPham_tenSanPham_length" CHECK (length(tenSanPham) <= 150),
	CONSTRAINT "ck_SanPham_loaiSanPham_length" CHECK (length(loaiSanPham) <= 100),
	CONSTRAINT "ck_SanPham_donViTinh_length" CHECK (length(donViTinh) <= 30),
	CONSTRAINT "ck_SanPham_giaBan_money" CHECK (typeof(giaBan) = 'integer' AND giaBan BETWEEN 0 AND 999999999999999999),
	CONSTRAINT "ck_SanPham_hinhAnh_length" CHECK (length(hinhAnh) <= 500),
	CONSTRAINT "ck_SanPham_nguongCanhBao_int" CHECK (typeof(nguongCanhBao) = 'integer' AND nguongCanhBao >= 0),
	CONSTRAINT visible_flag CHECK ("hienThi" IN (0, 1))
);

CREATE TABLE "DonHang" (
	"maDonHang" INTEGER NOT NULL,
	"maKhachHang" BIGINT NOT NULL,
	"maNguoiLap" BIGINT NOT NULL,
	"thoiDiemLap" DATETIME NOT NULL,
	"trangThai" VARCHAR(20) NOT NULL,
	"tongTien" DECIMAL(18, 2) NOT NULL,
	"phuongThucThanhToan" VARCHAR(20),
	"soTienNhan" DECIMAL(18, 2),
	"maNguoiThanhToan" BIGINT,
	"thoiDiemThanhToan" DATETIME,
	"maNguoiHuy" BIGINT,
	"thoiDiemHuy" DATETIME,
	PRIMARY KEY ("maDonHang"),
	CONSTRAINT "ck_DonHang_tongTien_money" CHECK (typeof(tongTien) = 'integer' AND tongTien BETWEEN 0 AND 999999999999999999),
	CONSTRAINT "ck_DonHang_soTienNhan_money" CHECK (typeof(soTienNhan) = 'integer' AND soTienNhan BETWEEN 0 AND 999999999999999999 OR soTienNhan IS NULL),
	FOREIGN KEY("maKhachHang") REFERENCES "KhachHang" ("maKhachHang"),
	FOREIGN KEY("maNguoiLap") REFERENCES "NhanVien" ("maNhanVien"),
	CONSTRAINT orderstatus CHECK ("trangThai" IN ('ChoThanhToan', 'DaThanhToan', 'DaHuy')),
	CONSTRAINT paymentmethod CHECK ("phuongThucThanhToan" IN ('TienMat', 'ChuyenKhoan')),
	FOREIGN KEY("maNguoiThanhToan") REFERENCES "NhanVien" ("maNhanVien"),
	FOREIGN KEY("maNguoiHuy") REFERENCES "NhanVien" ("maNhanVien")
);

CREATE TABLE "PhieuNhap" (
	"maPhieuNhap" INTEGER NOT NULL,
	"maNguoiLap" BIGINT NOT NULL,
	"ngayLap" DATETIME NOT NULL,
	"trangThai" VARCHAR(20) NOT NULL,
	"tongGiaTri" DECIMAL(18, 2) NOT NULL,
	"maNguoiXacNhan" BIGINT,
	"thoiDiemXacNhan" DATETIME,
	PRIMARY KEY ("maPhieuNhap"),
	CONSTRAINT "ck_PhieuNhap_tongGiaTri_money" CHECK (typeof(tongGiaTri) = 'integer' AND tongGiaTri BETWEEN 0 AND 999999999999999999),
	FOREIGN KEY("maNguoiLap") REFERENCES "NhanVien" ("maNhanVien"),
	CONSTRAINT receiptstatus CHECK ("trangThai" IN ('ChoXacNhan', 'DaXacNhan', 'DaHuy')),
	FOREIGN KEY("maNguoiXacNhan") REFERENCES "NhanVien" ("maNhanVien")
);

CREATE TABLE "SanPhamKichCo" (
	"maSanPham" VARCHAR(30) NOT NULL,
	"kichCo" VARCHAR(50) NOT NULL,
	"soLuongTon" INTEGER NOT NULL,
	PRIMARY KEY ("maSanPham", "kichCo"),
	CONSTRAINT "ck_SanPhamKichCo_maSanPham_length" CHECK (length(maSanPham) <= 30),
	CONSTRAINT "ck_SanPhamKichCo_kichCo_length" CHECK (length(kichCo) <= 50),
	CONSTRAINT "ck_SanPhamKichCo_soLuongTon_int" CHECK (typeof(soLuongTon) = 'integer' AND soLuongTon >= 0),
	FOREIGN KEY("maSanPham") REFERENCES "SanPham" ("maSanPham")
);

CREATE TABLE "TaiKhoan" (
	"maTaiKhoan" INTEGER NOT NULL,
	"maNhanVien" BIGINT NOT NULL,
	"tenDangNhap" VARCHAR(100) NOT NULL,
	"matKhau" VARCHAR(255) NOT NULL,
	"vaiTro" VARCHAR(20) NOT NULL,
	"trangThai" VARCHAR(20) NOT NULL,
	PRIMARY KEY ("maTaiKhoan"),
	CONSTRAINT "ck_TaiKhoan_tenDangNhap_length" CHECK (length(tenDangNhap) <= 100),
	CONSTRAINT "ck_TaiKhoan_matKhau_length" CHECK (length(matKhau) <= 255),
	UNIQUE ("maNhanVien"),
	FOREIGN KEY("maNhanVien") REFERENCES "NhanVien" ("maNhanVien"),
	UNIQUE ("tenDangNhap"),
	CONSTRAINT accountrole CHECK ("vaiTro" IN ('QuanLy', 'NhanVien')),
	CONSTRAINT accountstatus CHECK ("trangThai" IN ('DangHoatDong', 'VoHieuHoa'))
);

CREATE TABLE "ChiTietDonHang" (
	"maDonHang" BIGINT NOT NULL,
	"maSanPham" VARCHAR(30) NOT NULL,
	"kichCo" VARCHAR(50) NOT NULL,
	"soLuong" INTEGER NOT NULL,
	"donGiaBan" DECIMAL(18, 2) NOT NULL,
	"thanhTien" DECIMAL(18, 2) NOT NULL,
	PRIMARY KEY ("maDonHang", "maSanPham", "kichCo"),
	CONSTRAINT "ck_ChiTietDonHang_maSanPham_length" CHECK (length(maSanPham) <= 30),
	CONSTRAINT "ck_ChiTietDonHang_kichCo_length" CHECK (length(kichCo) <= 50),
	CONSTRAINT "ck_ChiTietDonHang_soLuong_int" CHECK (typeof(soLuong) = 'integer' AND soLuong >= 1),
	CONSTRAINT "ck_ChiTietDonHang_donGiaBan_money" CHECK (typeof(donGiaBan) = 'integer' AND donGiaBan BETWEEN 0 AND 999999999999999999),
	CONSTRAINT "ck_ChiTietDonHang_thanhTien_money" CHECK (typeof(thanhTien) = 'integer' AND thanhTien BETWEEN 0 AND 999999999999999999),
	FOREIGN KEY("maSanPham", "kichCo") REFERENCES "SanPhamKichCo" ("maSanPham", "kichCo"),
	FOREIGN KEY("maDonHang") REFERENCES "DonHang" ("maDonHang")
);

CREATE TABLE "ChiTietPhieuNhap" (
	"maPhieuNhap" BIGINT NOT NULL,
	"soDong" INTEGER NOT NULL,
	"maSanPham" VARCHAR(30) NOT NULL,
	"kichCo" VARCHAR(50) NOT NULL,
	"soLuong" INTEGER NOT NULL,
	"donGiaNhap" DECIMAL(18, 2) NOT NULL,
	"thanhTien" DECIMAL(18, 2) NOT NULL,
	PRIMARY KEY ("maPhieuNhap", "soDong"),
	CONSTRAINT "ck_ChiTietPhieuNhap_soDong_int" CHECK (typeof(soDong) = 'integer' AND soDong >= 1),
	CONSTRAINT "ck_ChiTietPhieuNhap_maSanPham_length" CHECK (length(maSanPham) <= 30),
	CONSTRAINT "ck_ChiTietPhieuNhap_kichCo_length" CHECK (length(kichCo) <= 50),
	CONSTRAINT "ck_ChiTietPhieuNhap_soLuong_int" CHECK (typeof(soLuong) = 'integer' AND soLuong >= 1),
	CONSTRAINT "ck_ChiTietPhieuNhap_donGiaNhap_money" CHECK (typeof(donGiaNhap) = 'integer' AND donGiaNhap BETWEEN 1 AND 999999999999999999),
	CONSTRAINT "ck_ChiTietPhieuNhap_thanhTien_money" CHECK (typeof(thanhTien) = 'integer' AND thanhTien BETWEEN 0 AND 999999999999999999),
	FOREIGN KEY("maSanPham", "kichCo") REFERENCES "SanPhamKichCo" ("maSanPham", "kichCo"),
	FOREIGN KEY("maPhieuNhap") REFERENCES "PhieuNhap" ("maPhieuNhap")
);

CREATE TABLE "LichSuTonKho" (
	"maBienDong" INTEGER NOT NULL,
	"maSanPham" VARCHAR(30) NOT NULL,
	"kichCo" VARCHAR(50) NOT NULL,
	"loaiBienDong" VARCHAR(20) NOT NULL,
	"soLuongTruoc" INTEGER NOT NULL,
	"soLuongSau" INTEGER NOT NULL,
	"lyDo" VARCHAR(500),
	"maNguoiThucHien" BIGINT NOT NULL,
	"thoiDiem" DATETIME NOT NULL,
	"maPhieuNhap" BIGINT,
	"maDonHang" BIGINT,
	PRIMARY KEY ("maBienDong"),
	CONSTRAINT "ck_LichSuTonKho_maSanPham_length" CHECK (length(maSanPham) <= 30),
	CONSTRAINT "ck_LichSuTonKho_kichCo_length" CHECK (length(kichCo) <= 50),
	CONSTRAINT "ck_LichSuTonKho_soLuongTruoc_int" CHECK (typeof(soLuongTruoc) = 'integer' AND soLuongTruoc >= 0),
	CONSTRAINT "ck_LichSuTonKho_soLuongSau_int" CHECK (typeof(soLuongSau) = 'integer' AND soLuongSau >= 0),
	CONSTRAINT "ck_LichSuTonKho_lyDo_length" CHECK (length(lyDo) <= 500),
	FOREIGN KEY("maSanPham", "kichCo") REFERENCES "SanPhamKichCo" ("maSanPham", "kichCo"),
	CONSTRAINT ck_movement_source CHECK ((loaiBienDong='NHAP' AND maPhieuNhap IS NOT NULL AND maDonHang IS NULL) OR (loaiBienDong='BAN' AND maDonHang IS NOT NULL AND maPhieuNhap IS NULL) OR (loaiBienDong='DIEU_CHINH' AND maPhieuNhap IS NULL AND maDonHang IS NULL AND lyDo IS NOT NULL AND length(trim(lyDo))>0)),
	CONSTRAINT movementtype CHECK ("loaiBienDong" IN ('NHAP', 'BAN', 'DIEU_CHINH')),
	FOREIGN KEY("maNguoiThucHien") REFERENCES "NhanVien" ("maNhanVien"),
	FOREIGN KEY("maPhieuNhap") REFERENCES "PhieuNhap" ("maPhieuNhap"),
	FOREIGN KEY("maDonHang") REFERENCES "DonHang" ("maDonHang")
);
CREATE TABLE alembic_version (version_num VARCHAR(32) NOT NULL PRIMARY KEY);
INSERT INTO alembic_version VALUES ('0003_rdm');
COMMIT;
