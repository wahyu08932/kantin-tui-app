"""
Modul Transaksi Penjualan (Bagian Anggota 3)
Mengelola pencatatan transaksi penjualan, pemotongan stok otomatis,
dan riwayat transaksi menggunakan JOIN 3 tabel.
"""

from datetime import date
import sqlite3
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.table import Table

from crud_produk import format_rupiah, tampilkan_semua_produk
from database import fetch_all, fetch_one, get_connection

console = Console()


def tampilkan_riwayat_transaksi() -> list[dict]:
    """Menampilkan riwayat transaksi lengkap (JOIN transaksi + produk + kategori)."""
    riwayat = fetch_all(
        """
        SELECT t.id_transaksi, t.kode_transaksi, t.tanggal,
               p.nama_produk, k.nama_kategori, t.jumlah, t.total_harga
        FROM transaksi t
        INNER JOIN produk p   ON t.id_produk   = p.id_produk
        INNER JOIN kategori k ON p.id_kategori = k.id_kategori
        ORDER BY t.tanggal DESC, t.id_transaksi DESC
        """
    )

    if not riwayat:
        console.print("[yellow]Belum ada data transaksi.[/yellow]")
        return []

    table = Table(title="Riwayat Transaksi Penjualan", show_lines=True)
    table.add_column("ID", style="cyan", justify="right", width=4)
    table.add_column("Kode", style="magenta")
    table.add_column("Tanggal", style="dim")
    table.add_column("Produk", style="bold white")
    table.add_column("Kategori", style="blue")
    table.add_column("Qty", justify="right")
    table.add_column("Total Harga", justify="right", style="green")

    for trx in riwayat:
        table.add_row(
            str(trx["id_transaksi"]),
            trx["kode_transaksi"],
            trx["tanggal"],
            trx["nama_produk"],
            trx["nama_kategori"],
            str(trx["jumlah"]),
            format_rupiah(trx["total_harga"]),
        )

    console.print(table)
    return riwayat


def catat_transaksi() -> None:
    """Mencatat penjualan baru dan otomatis mengurangi stok produk."""
    console.print(Panel("[bold cyan]Catat Transaksi Penjualan[/bold cyan]", expand=False))
    if not tampilkan_semua_produk():
        return

    id_produk_str = Prompt.ask("Masukkan ID produk yang dibeli").strip()
    jumlah_str = Prompt.ask("Jumlah beli (Qty)").strip()

    if not id_produk_str.isdigit() or not jumlah_str.isdigit():
        console.print("[red]Error: ID produk dan jumlah harus berupa angka.[/red]")
        return

    id_produk = int(id_produk_str)
    jumlah = int(jumlah_str)

    if jumlah <= 0:
        console.print("[red]Error: Jumlah pembelian harus lebih dari 0.[/red]")
        return

    produk = fetch_one(
        "SELECT id_produk, nama_produk, harga, stok FROM produk WHERE id_produk = ?",
        (id_produk,),
    )
    if produk is None:
        console.print(f"[red]Produk dengan ID {id_produk} tidak ditemukan.[/red]")
        return
    elif produk["stok"] < jumlah:
        console.print(
            f"[red]Stok tidak cukup! Stok '{produk['nama_produk']}' tersisa {produk['stok']}.[/red]"
        )
        return

    # Buat kode transaksi unik otomatis
    terakhir = fetch_one("SELECT COALESCE(MAX(id_transaksi), 0) AS max_id FROM transaksi")
    nomor_urut = (terakhir["max_id"] if terakhir else 0) + 1
    kode_trx = f"TRX-{date.today().strftime('%Y%m')}{nomor_urut:03d}"
    tanggal_hari_ini = date.today().isoformat()
    total_harga = produk["harga"] * jumlah

    try:
        with get_connection() as conn:
            conn.execute(
                """
                INSERT INTO transaksi (kode_transaksi, id_produk, jumlah, total_harga, tanggal)
                VALUES (?, ?, ?, ?, ?)
                """,
                (kode_trx, id_produk, jumlah, total_harga, tanggal_hari_ini),
            )
            conn.execute(
                "UPDATE produk SET stok = stok - ? WHERE id_produk = ?",
                (jumlah, id_produk),
            )
            conn.commit()
        console.print(
            f"[green]Transaksi {kode_trx} berhasil! Total: {format_rupiah(total_harga)}.[/green]"
        )
    except sqlite3.IntegrityError as err:
        console.print(f"[red]Gagal menyimpan transaksi: {err}[/red]")


def hapus_transaksi() -> None:
    """Menghapus transaksi dan mengembalikan stok produk terkait."""
    if not tampilkan_riwayat_transaksi():
        return

    id_input = Prompt.ask("Masukkan ID transaksi yang ingin dihapus").strip()
    if not id_input.isdigit():
        console.print("[red]Error: ID transaksi harus berupa angka.[/red]")
        return

    id_trx = int(id_input)
    trx = fetch_one(
        "SELECT id_transaksi, kode_transaksi, id_produk, jumlah FROM transaksi WHERE id_transaksi = ?",
        (id_trx,),
    )
    if trx is None:
        console.print(f"[red]Transaksi dengan ID {id_trx} tidak ditemukan.[/red]")
        return

    if not Confirm.ask(f"Hapus transaksi [bold]{trx['kode_transaksi']}[/bold] dan kembalikan stok?"):
        console.print("[yellow]Penghapusan dibatalkan.[/yellow]")
        return

    with get_connection() as conn:
        conn.execute("DELETE FROM transaksi WHERE id_transaksi = ?", (id_trx,))
        conn.execute(
            "UPDATE produk SET stok = stok + ? WHERE id_produk = ?",
            (trx["jumlah"], trx["id_produk"]),
        )
        conn.commit()

    console.print(f"[green]Transaksi {trx['kode_transaksi']} dihapus & stok dikembalikan.[/green]")


def menu_transaksi() -> None:
    """Sub-menu perulangan untuk modul transaksi."""
    opsi_menu = {
        "1": "Lihat Riwayat Transaksi",
        "2": "Catat Transaksi Baru",
        "3": "Hapus Transaksi",
        "0": "Kembali ke Menu Utama",
    }

    while True:
        teks_menu = "\n".join(f"[cyan][{k}][/cyan] {v}" for k, v in opsi_menu.items())
        console.print(Panel(teks_menu, title="Kelola Transaksi Penjualan", border_style="magenta"))
        pilihan = Prompt.ask("Pilih menu transaksi", choices=list(opsi_menu.keys()))

        if pilihan == "1":
            tampilkan_riwayat_transaksi()
        elif pilihan == "2":
            catat_transaksi()
        elif pilihan == "3":
            hapus_transaksi()
        elif pilihan == "0":
            break
