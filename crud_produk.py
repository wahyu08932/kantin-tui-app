"""
Modul CRUD Produk (Bagian Anggota 2)
Menyediakan operasi Create, Read, Update, Delete untuk tabel `produk`
yang berelasi dengan tabel `kategori`.
"""

import sqlite3
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.table import Table

from crud_kategori import tampilkan_semua_kategori
from database import execute_query, fetch_all, fetch_one

console = Console()


def format_rupiah(angka: int) -> str:
    """Mengubah integer menjadi format mata uang Rupiah."""
    return f"Rp {angka:,.0f}".replace(",", ".")


def tampilkan_semua_produk(kata_kunci: str = "") -> list[dict]:
    """READ: Menampilkan daftar produk beserta nama kategorinya (JOIN)."""
    if kata_kunci:
        pola = f"%{kata_kunci}%"
        daftar_produk = fetch_all(
            """
            SELECT p.id_produk, p.kode_produk, p.nama_produk,
                   k.nama_kategori, p.harga, p.stok
            FROM produk p
            INNER JOIN kategori k ON p.id_kategori = k.id_kategori
            WHERE p.nama_produk LIKE ? OR p.kode_produk LIKE ?
            ORDER BY p.id_produk ASC
            """,
            (pola, pola),
        )
    else:
        daftar_produk = fetch_all(
            """
            SELECT p.id_produk, p.kode_produk, p.nama_produk,
                   k.nama_kategori, p.harga, p.stok
            FROM produk p
            INNER JOIN kategori k ON p.id_kategori = k.id_kategori
            ORDER BY p.id_produk ASC
            """
        )

    if not daftar_produk:
        console.print("[yellow]Data produk tidak ditemukan.[/yellow]")
        return []

    table = Table(title="Daftar Produk Kantin", show_lines=True)
    table.add_column("ID", style="cyan", justify="right", width=4)
    table.add_column("Kode", style="magenta", width=9)
    table.add_column("Nama Produk", style="bold white")
    table.add_column("Kategori", style="blue")
    table.add_column("Harga", justify="right", style="green")
    table.add_column("Stok", justify="right")

    for item in daftar_produk:
        stok = item["stok"]
        if stok == 0:
            stok_teks = f"[bold red]{stok} (Habis)[/bold red]"
        elif stok < 5:
            stok_teks = f"[yellow]{stok} (Menipis)[/yellow]"
        else:
            stok_teks = f"[green]{stok}[/green]"

        table.add_row(
            str(item["id_produk"]),
            item["kode_produk"],
            item["nama_produk"],
            item["nama_kategori"],
            format_rupiah(item["harga"]),
            stok_teks,
        )

    console.print(table)
    return daftar_produk


def tambah_produk() -> None:
    """CREATE: Menambahkan produk baru dengan validasi kategori, harga, dan stok."""
    console.print(Panel("[bold cyan]Tambah Produk Baru[/bold cyan]", expand=False))
    if not tampilkan_semua_kategori():
        console.print("[red]Tambahkan minimal 1 kategori terlebih dahulu.[/red]")
        return

    kode = Prompt.ask("Kode produk (contoh: PRD-013)").strip().upper()
    nama = Prompt.ask("Nama produk").strip()
    harga_str = Prompt.ask("Harga satuan (angka)").strip()
    stok_str = Prompt.ask("Stok awal (angka)").strip()
    id_kat_str = Prompt.ask("ID Kategori").strip()

    # Validasi input
    if not kode or not nama:
        console.print("[red]Error: Kode dan nama produk tidak boleh kosong.[/red]")
        return
    elif not harga_str.isdigit() or not stok_str.isdigit() or not id_kat_str.isdigit():
        console.print("[red]Error: Harga, stok, dan ID kategori harus berupa angka >= 0.[/red]")
        return

    harga = int(harga_str)
    stok = int(stok_str)
    id_kategori = int(id_kat_str)

    kategori_ada = fetch_one(
        "SELECT id_kategori FROM kategori WHERE id_kategori = ?", (id_kategori,)
    )
    if kategori_ada is None:
        console.print(f"[red]Error: Kategori dengan ID {id_kategori} tidak ditemukan.[/red]")
        return

    try:
        execute_query(
            """
            INSERT INTO produk (kode_produk, nama_produk, harga, stok, id_kategori)
            VALUES (?, ?, ?, ?, ?)
            """,
            (kode, nama, harga, stok, id_kategori),
        )
        console.print(f"[green]Produk '{nama}' ({kode}) berhasil ditambahkan.[/green]")
    except sqlite3.IntegrityError:
        console.print(f"[red]Gagal: Kode produk '{kode}' sudah terdaftar (UNIQUE).[/red]")


def ubah_produk() -> None:
    """UPDATE: Mengubah data produk (nama, harga, stok, atau kategori)."""
    if not tampilkan_semua_produk():
        return

    id_input = Prompt.ask("Masukkan ID produk yang ingin diubah").strip()
    if not id_input.isdigit():
        console.print("[red]Error: ID produk harus berupa angka.[/red]")
        return

    id_produk = int(id_input)
    lama = fetch_one(
        """
        SELECT id_produk, kode_produk, nama_produk, harga, stok, id_kategori
        FROM produk WHERE id_produk = ?
        """,
        (id_produk,),
    )
    if lama is None:
        console.print(f"[red]Produk dengan ID {id_produk} tidak ditemukan.[/red]")
        return

    nama_baru = Prompt.ask("Nama produk baru", default=lama["nama_produk"]).strip()
    harga_str = Prompt.ask("Harga baru", default=str(lama["harga"])).strip()
    stok_str = Prompt.ask("Stok baru", default=str(lama["stok"])).strip()
    id_kat_str = Prompt.ask("ID Kategori baru", default=str(lama["id_kategori"])).strip()

    if not nama_baru:
        console.print("[red]Error: Nama produk tidak boleh kosong.[/red]")
        return
    elif not harga_str.isdigit() or not stok_str.isdigit() or not id_kat_str.isdigit():
        console.print("[red]Error: Harga, stok, dan ID kategori harus berupa angka >= 0.[/red]")
        return

    id_kategori_baru = int(id_kat_str)
    if fetch_one("SELECT id_kategori FROM kategori WHERE id_kategori = ?", (id_kategori_baru,)) is None:
        console.print(f"[red]Error: Kategori ID {id_kategori_baru} tidak ditemukan.[/red]")
        return

    execute_query(
        """
        UPDATE produk
        SET nama_produk = ?, harga = ?, stok = ?, id_kategori = ?
        WHERE id_produk = ?
        """,
        (nama_baru, int(harga_str), int(stok_str), id_kategori_baru, id_produk),
    )
    console.print(f"[green]Produk ID {id_produk} berhasil diperbarui.[/green]")


def hapus_produk() -> None:
    """DELETE: Menghapus produk berdasarkan ID."""
    if not tampilkan_semua_produk():
        return

    id_input = Prompt.ask("Masukkan ID produk yang ingin dihapus").strip()
    if not id_input.isdigit():
        console.print("[red]Error: ID produk harus berupa angka.[/red]")
        return

    id_produk = int(id_input)
    data = fetch_one(
        "SELECT id_produk, kode_produk, nama_produk FROM produk WHERE id_produk = ?",
        (id_produk,),
    )
    if data is None:
        console.print(f"[red]Produk dengan ID {id_produk} tidak ditemukan.[/red]")
        return

    if not Confirm.ask(f"Yakin ingin menghapus produk '[bold]{data['nama_produk']}[/bold]'?"):
        console.print("[yellow]Penghapusan dibatalkan.[/yellow]")
        return

    try:
        execute_query("DELETE FROM produk WHERE id_produk = ?", (id_produk,))
        console.print(f"[green]Produk '{data['nama_produk']}' berhasil dihapus.[/green]")
    except sqlite3.IntegrityError:
        console.print(
            "[red]Gagal: Produk sudah memiliki riwayat transaksi (Foreign Key constraint).[/red]"
        )


def menu_produk() -> None:
    """Sub-menu perulangan untuk manajemen tabel produk."""
    opsi_menu = {
        "1": "Lihat Semua Produk",
        "2": "Cari Produk",
        "3": "Tambah Produk",
        "4": "Ubah Produk",
        "5": "Hapus Produk",
        "0": "Kembali ke Menu Utama",
    }

    while True:
        teks_menu = "\n".join(f"[cyan][{k}][/cyan] {v}" for k, v in opsi_menu.items())
        console.print(Panel(teks_menu, title="Kelola Data Produk", border_style="green"))
        pilihan = Prompt.ask("Pilih menu produk", choices=list(opsi_menu.keys()))

        if pilihan == "1":
            tampilkan_semua_produk()
        elif pilihan == "2":
            kata_kunci = Prompt.ask("Masukkan nama/kode produk yang dicari").strip()
            tampilkan_semua_produk(kata_kunci)
        elif pilihan == "3":
            tambah_produk()
        elif pilihan == "4":
            ubah_produk()
        elif pilihan == "5":
            hapus_produk()
        elif pilihan == "0":
            break
