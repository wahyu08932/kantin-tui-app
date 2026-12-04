-- =============================================================
-- DDL: Struktur Basis Data Sistem Inventaris & Penjualan Kantin
-- DBMS: SQLite (aktifkan PRAGMA foreign_keys = ON)
-- =============================================================

PRAGMA foreign_keys = ON;

-- 1. Tabel Kategori Produk
CREATE TABLE IF NOT EXISTS kategori (
    id_kategori   INTEGER PRIMARY KEY AUTOINCREMENT,
    nama_kategori TEXT    NOT NULL UNIQUE,
    deskripsi     TEXT    NOT NULL
);

-- 2. Tabel Produk (berelasi Many-to-One ke kategori)
CREATE TABLE IF NOT EXISTS produk (
    id_produk     INTEGER PRIMARY KEY AUTOINCREMENT,
    kode_produk   TEXT    NOT NULL UNIQUE,
    nama_produk   TEXT    NOT NULL,
    harga         INTEGER NOT NULL CHECK (harga >= 0),
    stok          INTEGER NOT NULL CHECK (stok >= 0),
    id_kategori   INTEGER NOT NULL,
    FOREIGN KEY (id_kategori) REFERENCES kategori(id_kategori)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

-- 3. Tabel Transaksi Penjualan (berelasi Many-to-One ke produk)
CREATE TABLE IF NOT EXISTS transaksi (
    id_transaksi   INTEGER PRIMARY KEY AUTOINCREMENT,
    kode_transaksi TEXT    NOT NULL UNIQUE,
    id_produk      INTEGER NOT NULL,
    jumlah         INTEGER NOT NULL CHECK (jumlah > 0),
    total_harga    INTEGER NOT NULL CHECK (total_harga >= 0),
    tanggal        TEXT    NOT NULL,
    FOREIGN KEY (id_produk) REFERENCES produk(id_produk)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);
