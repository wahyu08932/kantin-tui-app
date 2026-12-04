-- =============================================================
-- QUERY ANALITIK & LAPORAN (JOIN, Agregasi, dan GROUP BY)
-- =============================================================

-- Query 1 (JOIN 2 Tabel):
-- Menampilkan daftar produk lengkap beserta nama kategorinya
SELECT
    p.id_produk,
    p.kode_produk,
    p.nama_produk,
    k.nama_kategori,
    p.harga,
    p.stok
FROM produk p
INNER JOIN kategori k ON p.id_kategori = k.id_kategori
ORDER BY p.id_produk ASC;

-- Query 2 (JOIN 3 Tabel + Agregasi SUM, COUNT + GROUP BY):
-- Rekap jumlah transaksi, total unit terjual, dan total omzet per kategori
SELECT
    k.nama_kategori,
    COUNT(t.id_transaksi)          AS jumlah_transaksi,
    COALESCE(SUM(t.jumlah), 0)     AS total_unit_terjual,
    COALESCE(SUM(t.total_harga),0) AS total_omzet
FROM kategori k
LEFT JOIN produk p    ON p.id_kategori = k.id_kategori
LEFT JOIN transaksi t ON t.id_produk   = p.id_produk
GROUP BY k.id_kategori, k.nama_kategori
ORDER BY total_omzet DESC;

-- Query 3 (JOIN + Agregasi SUM, COUNT + GROUP BY + ORDER BY):
-- Peringkat produk terlaris berdasarkan total unit terjual dan omzet
SELECT
    p.kode_produk,
    p.nama_produk,
    k.nama_kategori,
    COUNT(t.id_transaksi) AS kali_dibeli,
    SUM(t.jumlah)         AS total_terjual,
    SUM(t.total_harga)    AS total_pendapatan
FROM transaksi t
INNER JOIN produk p   ON t.id_produk   = p.id_produk
INNER JOIN kategori k ON p.id_kategori = k.id_kategori
GROUP BY p.id_produk, p.kode_produk, p.nama_produk, k.nama_kategori
ORDER BY total_terjual DESC, total_pendapatan DESC;

-- Query 4 (JOIN 3 Tabel):
-- Riwayat transaksi penjualan lengkap
SELECT
    t.id_transaksi,
    t.kode_transaksi,
    t.tanggal,
    p.nama_produk,
    k.nama_kategori,
    t.jumlah,
    t.total_harga
FROM transaksi t
INNER JOIN produk p   ON t.id_produk   = p.id_produk
INNER JOIN kategori k ON p.id_kategori = k.id_kategori
ORDER BY t.tanggal DESC, t.id_transaksi DESC;
