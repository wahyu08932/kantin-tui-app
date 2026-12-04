"""
Modul Laporan & Analitik (Bagian Anggota 4)
Memanfaatkan query JOIN, fungsi agregasi (SUM, COUNT), dan GROUP BY
untuk menampilkan ringkasan bisnis kantin dengan Rich.
"""

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table

from crud_produk import format_rupiah
from database import fetch_all

console = Console()


def laporan_omzet_per_kategori() -> None:
    """Laporan 1: Total transaksi, unit terjual, dan omzet per kategori (JOIN + GROUP BY)."""
    hasil = fetch_all(
        """
        SELECT
            k.nama_kategori,
            COUNT(t.id_transaksi)           AS jumlah_transaksi,
            COALESCE(SUM(t.jumlah), 0)      AS total_unit,
            COALESCE(SUM(t.total_harga), 0) AS total_omzet
        FROM kategori k
        LEFT JOIN produk p    ON p.id_kategori = k.id_kategori
        LEFT JOIN transaksi t ON t.id_produk   = p.id_produk
        GROUP BY k.id_kategori, k.nama_kategori
        ORDER BY total_omzet DESC
        """
    )

    table = Table(title="Laporan Omzet Penjualan per Kategori", show_lines=True)
    table.add_column("Kategori", style="bold white")
    table.add_column("Jml Transaksi", justify="right", style="cyan")
    table.add_column("Unit Terjual", justify="right", style="yellow")
    table.add_column("Total Omzet", justify="right", style="bold green")

    grand_total = 0
    for row in hasil:
        grand_total += row["total_omzet"]
        table.add_row(
            row["nama_kategori"],
            str(row["jumlah_transaksi"]),
            str(row["total_unit"]),
            format_rupiah(row["total_omzet"]),
        )

    console.print(table)
    console.print(
        Panel(
            f"[bold green]Total Keseluruhan Omzet: {format_rupiah(grand_total)}[/bold green]",
            expand=False,
        )
    )


def laporan_produk_terlaris() -> None:
    """Laporan 2: Peringkat produk paling laris berdasarkan unit terjual (JOIN + GROUP BY)."""
    hasil = fetch_all(
        """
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
        ORDER BY total_terjual DESC, total_pendapatan DESC
        """
    )

    if not hasil:
        console.print("[yellow]Belum ada data penjualan untuk dianalisis.[/yellow]")
        return

    table = Table(title="Peringkat Produk Terlaris", show_lines=True)
    table.add_column("#", justify="right", style="cyan", width=3)
    table.add_column("Kode", style="magenta")
    table.add_column("Nama Produk", style="bold white")
    table.add_column("Kategori", style="blue")
    table.add_column("Unit Terjual", justify="right", style="yellow")
    table.add_column("Pendapatan", justify="right", style="green")

    for idx, row in enumerate(hasil, start=1):
        table.add_row(
            str(idx),
            row["kode_produk"],
            row["nama_produk"],
            row["nama_kategori"],
            str(row["total_terjual"]),
            format_rupiah(row["total_pendapatan"]),
        )

    console.print(table)


def laporan_stok_menipis(batas_stok: int = 5) -> None:
    """Laporan 3: Daftar produk dengan stok di bawah batas minimum."""
    hasil = fetch_all(
        """
        SELECT p.kode_produk, p.nama_produk, k.nama_kategori, p.stok, p.harga
        FROM produk p
        INNER JOIN kategori k ON p.id_kategori = k.id_kategori
        WHERE p.stok < ?
        ORDER BY p.stok ASC
        """,
        (batas_stok,),
    )

    if not hasil:
        console.print(f"[green]Semua produk memiliki stok aman (>= {batas_stok}).[/green]")
        return

    table = Table(title=f"Peringatan Stok Menipis (< {batas_stok} unit)", show_lines=True)
    table.add_column("Kode", style="magenta")
    table.add_column("Nama Produk", style="bold white")
    table.add_column("Kategori", style="blue")
    table.add_column("Sisa Stok", justify="right", style="bold red")
    table.add_column("Harga Satuan", justify="right", style="green")

    for row in hasil:
        table.add_row(
            row["kode_produk"],
            row["nama_produk"],
            row["nama_kategori"],
            str(row["stok"]),
            format_rupiah(row["harga"]),
        )

    console.print(table)


def menu_laporan() -> None:
    """Sub-menu perulangan untuk fitur laporan analitik."""
    opsi_menu = {
        "1": "Laporan Omzet per Kategori (JOIN + GROUP BY)",
        "2": "Laporan Produk Terlaris (JOIN + GROUP BY)",
        "3": "Peringatan Stok Menipis",
        "0": "Kembali ke Menu Utama",
    }

    while True:
        teks_menu = "\n".join(f"[cyan][{k}][/cyan] {v}" for k, v in opsi_menu.items())
        console.print(Panel(teks_menu, title="Menu Laporan & Analitik", border_style="yellow"))
        pilihan = Prompt.ask("Pilih jenis laporan", choices=list(opsi_menu.keys()))

        if pilihan == "1":
            laporan_omzet_per_kategori()
        elif pilihan == "2":
            laporan_produk_terlaris()
        elif pilihan == "3":
            laporan_stok_menipis()
        elif pilihan == "0":
            break
