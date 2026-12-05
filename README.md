# Sistem Inventaris & Penjualan Kantin Mini (Aplikasi TUI)

Proyek Capstone gabungan mata kuliah **Dasar-Dasar Pemrograman** dan **Konsep Basis Data**.

---

## a. Deskripsi Aplikasi dan Studi Kasus

**Studi Kasus:** Pengelolaan stok barang dan pencatatan penjualan harian pada kantin kampus/toko mini yang sebelumnya masih dicatat secara manual. Pencatatan manual sering menimbulkan kesalahan hitung omzet, stok barang habis tanpa peringatan, dan kesulitan mengetahui kategori produk yang paling laris.

**Solusi:** Aplikasi **TUI (Text-based User Interface)** berbasis Python menggunakan library **Rich** untuk tampilan tabel/panel terminal yang rapi, serta **SQLite (`sqlite3`)** sebagai DBMS relasional. Seluruh operasi basis data menggunakan *parameterized query* (`?`) untuk mencegah SQL Injection dan menerapkan validasi input berbasis percabangan.

---

## b. Struktur Basis Data

Basis data terdiri dari **3 tabel yang saling berelasi** (lihat definisi lengkap pada `sql/schema.sql`, data awal minimal 10 baris/tabel pada `sql/seed.sql`, dan kumpulan query analitik pada `sql/queries.sql`):

### Diagram Relasi (ERD Ringkas)

```text
+------------------+       1     N +------------------+       1     N +--------------------+
|     kategori     |---------------|      produk      |---------------|     transaksi      |
+------------------+               +------------------+               +--------------------+
| PK id_kategori   |               | PK id_produk     |               | PK id_transaksi    |
| UQ nama_kategori |               | UQ kode_produk   |               | UQ kode_transaksi  |
|    deskripsi     |               |    nama_produk   |               | FK id_produk       |
+------------------+               |    harga         |               |    jumlah          |
                                   |    stok          |               |    total_harga     |
                                   | FK id_kategori   |               |    tanggal         |
                                   +------------------+               +--------------------+
```

### Detail Tabel & Constraint

1. **`kategori`** *(10 baris data sampel)*
   - `id_kategori` (`INTEGER`, `PRIMARY KEY AUTOINCREMENT`)
   - `nama_kategori` (`TEXT`, `NOT NULL`, `UNIQUE`)
   - `deskripsi` (`TEXT`, `NOT NULL`)
2. **`produk`** *(12 baris data sampel)*
   - `id_produk` (`INTEGER`, `PRIMARY KEY AUTOINCREMENT`)
   - `kode_produk` (`TEXT`, `NOT NULL`, `UNIQUE`)
   - `nama_produk` (`TEXT`, `NOT NULL`)
   - `harga` (`INTEGER`, `NOT NULL`, `CHECK (harga >= 0)`)
   - `stok` (`INTEGER`, `NOT NULL`, `CHECK (stok >= 0)`)
   - `id_kategori` (`INTEGER`, `NOT NULL`, `FOREIGN KEY` → `kategori(id_kategori)`)
3. **`transaksi`** *(12 baris data sampel)*
   - `id_transaksi` (`INTEGER`, `PRIMARY KEY AUTOINCREMENT`)
   - `kode_transaksi` (`TEXT`, `NOT NULL`, `UNIQUE`)
   - `id_produk` (`INTEGER`, `NOT NULL`, `FOREIGN KEY` → `produk(id_produk)`)
   - `jumlah` (`INTEGER`, `NOT NULL`, `CHECK (jumlah > 0)`)
   - `total_harga` (`INTEGER`, `NOT NULL`, `CHECK (total_harga >= 0)`)
   - `tanggal` (`TEXT`, `NOT NULL`)

---

## c. Daftar Fitur & Tangkapan Layar

1. **Dashboard & Menu Utama Interaktif:** Menampilkan ringkasan total produk, jumlah produk stok menipis (`< 5`), total transaksi, total omzet, serta navigasi perulangan menu hingga user memilih keluar.
2. **CRUD Kategori (`crud_kategori.py`):** Lihat semua kategori, tambah kategori baru, ubah kategori, dan hapus kategori (dilindungi `FOREIGN KEY RESTRICT`).
3. **CRUD Produk (`crud_produk.py`):** Lihat daftar produk lengkap dengan nama kategori (`JOIN`) dan indikator warna stok, cari produk, tambah produk, ubah produk, dan hapus produk.
4. **Transaksi Penjualan (`transaksi.py`):** Catat transaksi penjualan (otomatis menghitung `total_harga` dan mengurangi stok produk dengan validasi stok cukup), lihat riwayat transaksi (`JOIN` 3 tabel), dan hapus transaksi (mengembalikan stok).
5. **Laporan & Analitik (`laporan.py`):**
   - Laporan Omzet & Unit Terjual per Kategori (`LEFT JOIN` 3 tabel + `COUNT` + `SUM` + `GROUP BY`)
   - Laporan Peringkat Produk Terlaris (`INNER JOIN` 3 tabel + `SUM` + `GROUP BY` + `ORDER BY DESC`)
   - Laporan Peringatan Stok Menipis (`WHERE stok < 5`)

### Tangkapan Layar (Screenshots)
> *Catatan untuk kelompok: Ambil tangkapan layar saat menjalankan `python main.py`, simpan di folder `docs/screenshots/`, lalu sesuaikan nama filenya di bawah ini.*

| Menu Utama & Dashboard | CRUD Produk |
| --- | --- |
| ![Menu Utama](docs/screenshots/menu-utama.png) | ![CRUD Produk](docs/screenshots/crud-produk.png) |

| Transaksi Penjualan | Laporan Omzet (JOIN + GROUP BY) |
| --- | --- |
| ![Transaksi](docs/screenshots/transaksi.png) | ![Laporan Omzet](docs/screenshots/laporan-omzet.png) |

---

## d. Pembagian Tugas Anggota Kelompok

| Anggota | Nama & NIM | Branch GitHub | File Tanggung Jawab | Ringkasan Tugas |
| --- | --- | --- | --- | --- |
| **Anggota 1** | `[I Gede Wahyu Widaitmika]` (`[2601010031]`) | `feat/database` | `sql/schema.sql`, `sql/seed.sql`, `sql/queries.sql`, `database.py` | Perancangan 3 tabel berelasi + constraint, data sampel minimal 10 baris/tabel, query JOIN & GROUP BY, serta modul koneksi SQLite & helper parameterized query. |
| **Anggota 2** | `[I Kadek Oka Artana]` (`[2601010047]`) | `feat/crud-master` | `crud_kategori.py`, `crud_produk.py` | Implementasi CRUD lengkap tabel `kategori` dan `produk`, validasi input, penanganan error constraint, serta tampilan tabel Rich. |
| **Anggota 3** | `[Wahyu Rizky Widya Perdana]` (`[2601010026]`) | `feat/transaksi` | `transaksi.py` | Implementasi pencatatan transaksi penjualan, validasi & pemotongan/pengembalian stok otomatis, serta riwayat transaksi menggunakan JOIN 3 tabel. |
| **Anggota 4** | `[Putu Suryanata Pramudya Madana]` (`[2601010052]`) | `feat/laporan-ui` | `laporan.py`, `main.py`, `README.md`, `requirements.txt` | Implementasi 3 fitur laporan analitik (JOIN + agregasi GROUP BY), dashboard ringkasan & menu utama perulangan TUI, serta penyusunan dokumentasi `README.md`. |

---

## e. Cara Instalasi & Cara Menjalankan Aplikasi

### Prasyarat
- Python 3.10 atau lebih baru
- `pip` (Python package manager)

### Langkah Instalasi & Menjalankan

1. **Clone repository kelompok:**
   ```bash
   git clone https://github.com/<username-kelompok>/<nama-repo>.git
   cd <nama-repo>
   ```
2. **Install dependency (`rich`):**
   ```bash
   pip install -r requirements.txt
   ```
3. **Jalankan aplikasi:**
   ```bash
   python main.py
   ```
   > Saat pertama kali dijalankan, `init_database()` akan otomatis membuat file `kantin.db` dari `sql/schema.sql` dan mengisi data sampel awal dari `sql/seed.sql`.

---

## Struktur Folder Proyek

```text
kantin-tui-app/
├── sql/
│   ├── schema.sql        # DDL: CREATE TABLE + constraint (Anggota 1)
│   ├── seed.sql          # DML: INSERT minimal 10 baris/tabel (Anggota 1)
│   └── queries.sql       # Query JOIN, agregasi, & GROUP BY (Anggota 1)
├── database.py           # Koneksi SQLite & helper parameterized query (Anggota 1)
├── crud_kategori.py      # CRUD tabel kategori (Anggota 2)
├── crud_produk.py        # CRUD tabel produk (Anggota 2)
├── transaksi.py          # Pencatatan & riwayat transaksi (Anggota 3)
├── laporan.py            # Laporan JOIN & GROUP BY (Anggota 4)
├── main.py               # Menu utama TUI & entry point (Anggota 4)
├── requirements.txt      # Daftar library Python (Anggota 4)
├── .gitignore            # Abaikan cache & file .db runtime
└── README.md             # Laporan proyek kelompok (Anggota 4)
```
