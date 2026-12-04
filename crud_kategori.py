"""
Modul CRUD Kategori (Bagian Anggota 2)
Menyediakan operasi Create, Read, Update, Delete untuk tabel `kategori`
menggunakan Rich TUI, validasi input, dan parameterized query.
"""

import sqlite3
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.table import Table

from database import execute_query, fetch_all, fetch_one

console = Console()


def tampilkan_semua_kategori() -> list[dict]:
    """READ: Menampilkan seluruh daftar kategori dalam bentuk Rich Table."""
    daftar_kategori = fetch_all(
        "SELECT id_kategori, nama_kategori, deskripsi FROM kategori ORDER BY id_kategori ASC"
    )

    if not daftar_kategori:
        console.print("[yellow]Belum ada data kategori.[/yellow]")
        return []

    table = Table(title="Daftar Kategori Produk", show_lines=True)
    table.add_column("ID", style="cyan", justify="right", width=5)
    table.add_column("Nama Kategori", style="bold white")
    table.add_column("Deskripsi", style="dim")

    for kat in daftar_kategori:
        table.add_row(
            str(kat["id_kategori"]),
            kat["nama_kategori"],
            kat["deskripsi"],
        )

    console.print(table)
    return daftar_kategori


def tambah_kategori() -> None:
    """CREATE: Menambahkan kategori baru dengan validasi input."""
    console.print(Panel("[bold cyan]Tambah Kategori Baru[/bold cyan]", expand=False))
    nama = Prompt.ask("Nama kategori").strip()
    deskripsi = Prompt.ask("Deskripsi singkat").strip()

    # Validasi input menggunakan percabangan
    if not nama:
        console.print("[red]Error: Nama kategori tidak boleh kosong.[/red]")
        return
    elif not deskripsi:
        console.print("[red]Error: Deskripsi tidak boleh kosong.[/red]")
        return

    try:
        execute_query(
            "INSERT INTO kategori (nama_kategori, deskripsi) VALUES (?, ?)",
            (nama, deskripsi),
        )
        console.print(f"[green]Berhasil menambahkan kategori '{nama}'.[/green]")
    except sqlite3.IntegrityError:
        console.print(f"[red]Gagal: Kategori '{nama}' sudah terdaftar (UNIQUE).[/red]")


def ubah_kategori() -> None:
    """UPDATE: Mengubah nama atau deskripsi kategori berdasarkan ID."""
    if not tampilkan_semua_kategori():
        return

    id_input = Prompt.ask("Masukkan ID kategori yang ingin diubah").strip()
    if not id_input.isdigit():
        console.print("[red]Error: ID harus berupa angka.[/red]")
        return

    id_kategori = int(id_input)
    data_lama = fetch_one(
        "SELECT id_kategori, nama_kategori, deskripsi FROM kategori WHERE id_kategori = ?",
        (id_kategori,),
    )
    if data_lama is None:
        console.print(f"[red]Kategori dengan ID {id_kategori} tidak ditemukan.[/red]")
        return

    nama_baru = Prompt.ask("Nama kategori baru", default=data_lama["nama_kategori"]).strip()
    deskripsi_baru = Prompt.ask("Deskripsi baru", default=data_lama["deskripsi"]).strip()

    if not nama_baru or not deskripsi_baru:
        console.print("[red]Error: Nama dan deskripsi tidak boleh kosong.[/red]")
        return

    try:
        execute_query(
            "UPDATE kategori SET nama_kategori = ?, deskripsi = ? WHERE id_kategori = ?",
            (nama_baru, deskripsi_baru, id_kategori),
        )
        console.print(f"[green]Kategori ID {id_kategori} berhasil diperbarui.[/green]")
    except sqlite3.IntegrityError:
        console.print(f"[red]Gagal: Nama kategori '{nama_baru}' sudah dipakai.[/red]")


def hapus_kategori() -> None:
    """DELETE: Menghapus kategori berdasarkan ID (dilindungi FK RESTRICT)."""
    if not tampilkan_semua_kategori():
        return

    id_input = Prompt.ask("Masukkan ID kategori yang ingin dihapus").strip()
    if not id_input.isdigit():
        console.print("[red]Error: ID harus berupa angka.[/red]")
        return

    id_kategori = int(id_input)
    data = fetch_one(
        "SELECT id_kategori, nama_kategori FROM kategori WHERE id_kategori = ?",
        (id_kategori,),
    )
    if data is None:
        console.print(f"[red]Kategori dengan ID {id_kategori} tidak ditemukan.[/red]")
        return

    if not Confirm.ask(f"Yakin ingin menghapus kategori '[bold]{data['nama_kategori']}[/bold]'?"):
        console.print("[yellow]Penghapusan dibatalkan.[/yellow]")
        return

    try:
        execute_query("DELETE FROM kategori WHERE id_kategori = ?", (id_kategori,))
        console.print(f"[green]Kategori '{data['nama_kategori']}' berhasil dihapus.[/green]")
    except sqlite3.IntegrityError:
        console.print(
            "[red]Gagal: Kategori masih digunakan oleh produk (Foreign Key constraint).[/red]"
        )


def menu_kategori() -> None:
    """Sub-menu perulangan untuk manajemen tabel kategori."""
    opsi_menu = {
        "1": "Lihat Semua Kategori",
        "2": "Tambah Kategori",
        "3": "Ubah Kategori",
        "4": "Hapus Kategori",
        "0": "Kembali ke Menu Utama",
    }

    while True:
        teks_menu = "\n".join(f"[cyan][{k}][/cyan] {v}" for k, v in opsi_menu.items())
        console.print(Panel(teks_menu, title="Kelola Data Kategori", border_style="cyan"))
        pilihan = Prompt.ask("Pilih menu kategori", choices=list(opsi_menu.keys()))

        if pilihan == "1":
            tampilkan_semua_kategori()
        elif pilihan == "2":
            tambah_kategori()
        elif pilihan == "3":
            ubah_kategori()
        elif pilihan == "4":
            hapus_kategori()
        elif pilihan == "0":
            break
