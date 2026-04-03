-- Tabel Users (Admin & Kasir)
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    role TEXT NOT NULL
);

-- Tabel Menu & Stok
CREATE TABLE IF NOT EXISTS menu (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nama_menu TEXT NOT NULL,
    kategori TEXT NOT NULL,
    harga INTEGER NOT NULL,
    stok INTEGER NOT NULL
);

-- Tabel Transaksi Utama
CREATE TABLE IF NOT EXISTS transaksi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tanggal DATETIME DEFAULT CURRENT_TIMESTAMP,
    kasir_id INTEGER,
    total_harga INTEGER,
    bayar INTEGER,
    kembalian INTEGER,
    FOREIGN KEY(kasir_id) REFERENCES users(id)
);

-- Tabel Detail Pesanan per Transaksi
CREATE TABLE IF NOT EXISTS detail_transaksi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    transaksi_id INTEGER,
    menu_id INTEGER,
    jumlah INTEGER,
    subtotal INTEGER,
    FOREIGN KEY(transaksi_id) REFERENCES transaksi(id),
    FOREIGN KEY(menu_id) REFERENCES menu(id)
);