-- =============================================================
-- DML: Data Sampel Awal (Minimal 10 baris pada setiap tabel)
-- =============================================================

PRAGMA foreign_keys = ON;

-- 1. Data Sampel Tabel kategori (10 baris)
INSERT OR IGNORE INTO kategori (id_kategori, nama_kategori, deskripsi) VALUES
(1,  'Makanan Berat',    'Nasi, mie, dan lauk pauk utama'),
(2,  'Makanan Ringan',   'Camilan kemasan, keripik, dan roti'),
(3,  'Minuman Dingin',   'Es teh, es jeruk, dan minuman botol dingin'),
(4,  'Minuman Panas',    'Kopi seduh, teh hangat, dan cokelat panas'),
(5,  'Kue & Jajanan',    'Gorengan, risoles, dan kue basah'),
(6,  'Buah & Salad',     'Buah potong segar dan salad buah'),
(7,  'Alat Tulis',       'Pulpen, buku catatan, dan perlengkapan kuliah'),
(8,  'Kopi & Susu',      'Kopi susu kekinian dan susu UHT'),
(9,  'Es Krim & Dessert','Es krim cup, puding, dan jelly'),
(10, 'Kebutuhan Harian', 'Tisu, masker, dan hand sanitizer');

-- 2. Data Sampel Tabel produk (12 baris)
INSERT OR IGNORE INTO produk (id_produk, kode_produk, nama_produk, harga, stok, id_kategori) VALUES
(1,  'PRD-001', 'Nasi Goreng Spesial',  15000, 18, 1),
(2,  'PRD-002', 'Mie Goreng Telur',     12000, 22, 1),
(3,  'PRD-003', 'Keripik Singkong',      5000, 30, 2),
(4,  'PRD-004', 'Roti Cokelat Keju',     7000, 14, 2),
(5,  'PRD-005', 'Es Teh Manis',          4000, 40, 3),
(6,  'PRD-006', 'Air Mineral 600ml',     4000, 50, 3),
(7,  'PRD-007', 'Kopi Hitam Panas',      6000, 25, 4),
(8,  'PRD-008', 'Risoles Mayo',          3500,  4, 5),
(9,  'PRD-009', 'Salad Buah Cup',       12000,  3, 6),
(10, 'PRD-010', 'Pulpen Gel Hitam',      4500, 20, 7),
(11, 'PRD-011', 'Es Kopi Susu Gula Aren',14000,  2, 8),
(12, 'PRD-012', 'Puding Cokelat Vla',    8000, 10, 9);

-- 3. Data Sampel Tabel transaksi (12 baris)
INSERT OR IGNORE INTO transaksi (id_transaksi, kode_transaksi, id_produk, jumlah, total_harga, tanggal) VALUES
(1,  'TRX-2026001', 1,  2, 30000, '2026-11-25'),
(2,  'TRX-2026002', 5,  3, 12000, '2026-11-25'),
(3,  'TRX-2026003', 2,  1, 12000, '2026-11-26'),
(4,  'TRX-2026004', 11, 2, 28000, '2026-11-26'),
(5,  'TRX-2026005', 8,  4, 14000, '2026-11-27'),
(6,  'TRX-2026006', 3,  3, 15000, '2026-11-27'),
(7,  'TRX-2026007', 6,  5, 20000, '2026-11-28'),
(8,  'TRX-2026008', 9,  2, 24000, '2026-11-28'),
(9,  'TRX-2026009', 1,  3, 45000, '2026-11-29'),
(10, 'TRX-2026010', 10, 2,  9000, '2026-11-29'),
(11, 'TRX-2026011', 11, 3, 42000, '2026-11-30'),
(12, 'TRX-2026012', 4,  2, 14000, '2026-12-01');
