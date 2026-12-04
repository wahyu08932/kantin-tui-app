"""
Aplikasi TUI Sistem Inventaris & Penjualan Kantin Mini (Bagian Anggota 4)
Entry point utama dengan perulangan menu, ringkasan dashboard, dan opsi keluar.
"""

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

from crud_kategori import menu_kategori
from crud_produk import format_rupiah, menu_produk
from database import fetch_one, init_database
from laporan import menu_laporan
from transaksi import menu_transaksi

console = Console()


def tampilkan_ringkasan() -> None:
    """Menampilkan panel ringkasan singkat kondisi database di menu utama."""
    stat_produk = fetch_one("SELECT COUNT(*) AS total FROM produk") or {"total": 0}
    stat_trx = fetch_one(
        "SELECT COUNT(*) AS total, COALESCE(SUM(total_harga), 0) AS omzet FROM transaksi"
    ) or {"total": 0, "omzet": 0}
    stat_menipis = fetch_one("SELECT COUNT(*) AS total FROM produk WHERE stok < 5") or {"total": 0}

    ringkasan = (
        f"[bold white]Total Produk:[/bold white] [cyan]{stat_produk['total']}[/cyan]   |   "
        f"[bold white]Stok Menipis (<5):[/bold white] [red]{stat_menipis['total']}[/red]   |   "
        f"[bold white]Total Transaksi:[/bold white] [magenta]{stat_trx['total']}[/magenta]   |   "
        f"[bold white]Total Omzet:[/bold white] [green]{format_rupiah(stat_trx['omzet'])}[/green]"
    )
    console.print(Panel(ringkasan, title="SISTEM INVENTARIS & PENJUALAN KANTIN", border_style="bright_blue"))


def main() -> None:
    """Fungsi utama aplikasi dengan perulangan menu dan opsi keluar."""
    init_database()

    menu_utama = {
        "1": "Kelola Kategori Produk (CRUD)",
        "2": "Kelola Data Produk (CRUD)",
        "3": "Transaksi Penjualan",
        "4": "Laporan & Analitik (JOIN + GROUP BY)",
        "0": "Keluar",
    }

    while True:
        console.print()
        tampilkan_ringkasan()

        daftar_opsi = "\n".join(f"[bold cyan][{k}][/bold cyan] {v}" for k, v in menu_utama.items())
        console.print(Panel(daftar_opsi, title="Menu Utama", border_style="blue"))

        pilihan = Prompt.ask("Pilih menu", choices=list(menu_utama.keys()))

        if pilihan == "1":
            menu_kategori()
        elif pilihan == "2":
            menu_produk()
        elif pilihan == "3":
            menu_transaksi()
        elif pilihan == "4":
            menu_laporan()
        elif pilihan == "0":
            console.print("[bold green]Terima kasih telah menggunakan Aplikasi Kantin TUI![/bold green]")
            break


if __name__ == "__main__":
    main()
