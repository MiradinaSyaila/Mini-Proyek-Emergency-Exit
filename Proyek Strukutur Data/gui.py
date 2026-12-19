import tkinter as tk
from tkinter import ttk, messagebox

from gedung import BuildingManager
from gedung.peta_default import (
    load_default_map,
    load_sample_occupants,
    get_titik_kumpul,
)
from struktur import Graph, EvacuationQueue, EvacuationLog
from main import sinkron_status_ruangan, bangun_tree


JENIS = ["Ruangan", "Koridor", "Tangga", "Pintu Keluar"]

WARNA_JENIS = {
    "Ruangan": "#bfdbfe",
    "Koridor": "#e5e7eb",
    "Tangga": "#fde68a",
    "Pintu Keluar": "#bbf7d0",
}

# Posisi tiap lokasi di kanvas untuk denah bawaan (peta_default.py).
# Lokasi baru yang ditambahkan lewat GUI diletakkan otomatis di baris bawah.
POSISI_DEFAULT = {
    "R201": (120, 75),
    "R202": (580, 75),
    "COR-B": (120, 150),
    "COR-C": (580, 150),
    "ST-1": (120, 270),
    "COR-A": (280, 270),
    "LOBI": (440, 270),
    "ST-2": (580, 270),
    "R101": (200, 375),
    "EXIT-A": (350, 375),
    "EXIT-B": (440, 375),
}


class AplikasiEvakuasi(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Emergency Evacuation Simulator")
        self.geometry("1290x660")
        self.minsize(1150, 620)

        # Struktur data dari project
        self.manager = BuildingManager()
        self.graph = Graph()
        self.log = EvacuationLog()
        load_default_map(self.manager, self.graph)
        load_sample_occupants(self.manager)

        # State GUI
        self.posisi = dict(POSISI_DEFAULT)
        self.rute_sorot = []
        self.sedang_simulasi = False
        self.antrean = None
        self.daftar_combo = []

        self.buat_layout()
        self.refresh_semua()

    # ------------------------------------------------------------
    # LAYOUT
    # ------------------------------------------------------------
    def buat_layout(self):
        self.status_var = tk.StringVar(value="Siap.")
        ttk.Label(
            self, textvariable=self.status_var,
            anchor="w", relief="sunken", padding=(6, 2)
        ).pack(side="bottom", fill="x")

        kiri = ttk.Frame(self)
        kiri.pack(side="left", fill="both", expand=True, padx=8, pady=8)

        self.canvas = tk.Canvas(
            kiri, width=700, height=530, bg="white",
            highlightthickness=1, highlightbackground="#cbd5e1"
        )
        self.canvas.pack(fill="both", expand=True)

        kanan = ttk.Frame(self)
        kanan.pack(side="right", fill="y", padx=(0, 8), pady=8)

        self.notebook = ttk.Notebook(kanan, width=520)
        self.notebook.pack(fill="both", expand=True)

        self.buat_tab_bangunan()
        self.buat_tab_penghuni()
        self.buat_tab_jalur()
        self.buat_tab_simulasi()
        self.buat_tab_rekap()
        self.buat_tab_struktur()

    # --- helper widget -------------------------------------------
    def buat_tabel(self, parent, kolom, lebar, tinggi=7):
        frame = ttk.Frame(parent)
        tree = ttk.Treeview(
            frame, columns=[k for k, _ in kolom],
            show="headings", height=tinggi, selectmode="browse"
        )
        for (kunci, judul), w in zip(kolom, lebar):
            tree.heading(kunci, text=judul)
            tree.column(kunci, width=w, anchor="w")

        sb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        return frame, tree

    def buat_teks(self, parent, tinggi):
        frame = ttk.Frame(parent)
        teks = tk.Text(
            frame, height=tinggi, wrap="word",
            state="disabled", font="TkFixedFont"
        )
        sb = ttk.Scrollbar(frame, orient="vertical", command=teks.yview)
        teks.configure(yscrollcommand=sb.set)
        teks.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        return frame, teks

    def buat_combo(self, parent, lebar=14):
        combo = ttk.Combobox(parent, width=lebar, state="readonly")
        self.daftar_combo.append(combo)
        return combo

    def set_teks(self, widget, isi):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", isi)
        widget.configure(state="disabled")

    def tambah_teks(self, widget, baris):
        widget.configure(state="normal")
        widget.insert("end", baris + "\n")
        widget.see("end")
        widget.configure(state="disabled")

    def set_status(self, pesan):
        self.status_var.set(pesan)

    def peringatan(self, pesan):
        self.set_status(pesan)
        messagebox.showwarning("Peringatan", pesan, parent=self)

    def terkunci(self):
        if self.sedang_simulasi:
            self.set_status("Tunggu simulasi selesai dulu.")
            return True
        return False

    def terpilih(self, tree):
        pilihan = tree.selection()
        return pilihan[0] if pilihan else None

    # ------------------------------------------------------------
    # TAB: BANGUNAN
    # ------------------------------------------------------------
    def buat_tab_bangunan(self):
        tab = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(tab, text="Bangunan")

        # Tambah lokasi
        f = ttk.LabelFrame(tab, text="Tambah lokasi", padding=6)
        f.pack(fill="x")

        ttk.Label(f, text="ID").grid(row=0, column=0, sticky="w")
        self.ent_id_lokasi = ttk.Entry(f, width=12)
        self.ent_id_lokasi.grid(row=0, column=1, padx=4, pady=2)

        ttk.Label(f, text="Nama").grid(row=0, column=2, sticky="w")
        self.ent_nama_lokasi = ttk.Entry(f, width=18)
        self.ent_nama_lokasi.grid(row=0, column=3, padx=4, pady=2)

        ttk.Label(f, text="Jenis").grid(row=1, column=0, sticky="w")
        self.cb_jenis = ttk.Combobox(
            f, values=JENIS, width=12, state="readonly"
        )
        self.cb_jenis.current(0)
        self.cb_jenis.grid(row=1, column=1, padx=4, pady=2)

        ttk.Button(
            f, text="Tambah", command=self.tambah_lokasi
        ).grid(row=1, column=3, sticky="e", padx=4)

        # Tabel ruangan + tombol status
        frame_tabel, self.tree_ruangan = self.buat_tabel(
            tab,
            [("id", "ID"), ("nama", "Nama"),
             ("jenis", "Jenis"), ("status", "Status")],
            [70, 150, 100, 80], tinggi=9
        )
        frame_tabel.pack(fill="both", expand=True, pady=6)

        ttk.Button(
            tab, text="Aktifkan / Tutup lokasi terpilih",
            command=self.toggle_lokasi
        ).pack(fill="x")

        # Koneksi
        k = ttk.LabelFrame(tab, text="Jalur antar lokasi", padding=6)
        k.pack(fill="x", pady=(8, 0))

        ttk.Label(k, text="Lokasi 1").grid(row=0, column=0, sticky="w")
        self.cb_a = self.buat_combo(k)
        self.cb_a.grid(row=0, column=1, padx=4, pady=2)

        ttk.Label(k, text="Lokasi 2").grid(row=0, column=2, sticky="w")
        self.cb_b = self.buat_combo(k)
        self.cb_b.grid(row=0, column=3, padx=4, pady=2)

        tombol = ttk.Frame(k)
        tombol.grid(row=1, column=0, columnspan=4, pady=(4, 0))
        ttk.Button(
            tombol, text="Hubungkan", command=self.hubungkan
        ).pack(side="left", padx=2)
        ttk.Button(
            tombol, text="Tutup jalur", command=self.tutup_jalur
        ).pack(side="left", padx=2)
        ttk.Button(
            tombol, text="Buka jalur", command=self.buka_jalur
        ).pack(side="left", padx=2)

    def tambah_lokasi(self):
        if self.terkunci():
            return

        room_id = self.ent_id_lokasi.get().strip().upper()
        nama = self.ent_nama_lokasi.get().strip()
        jenis = self.cb_jenis.get()

        ok, pesan = self.manager.add_room(room_id, nama, jenis)

        if not ok:
            self.peringatan(pesan)
            return

        self.graph.add_node(room_id, nama, jenis)
        self.ent_id_lokasi.delete(0, "end")
        self.ent_nama_lokasi.delete(0, "end")
        self.set_status(pesan)
        self.refresh_semua()

    def toggle_lokasi(self):
        if self.terkunci():
            return

        room_id = self.terpilih(self.tree_ruangan)

        if room_id is None:
            self.peringatan("Pilih lokasi di tabel dulu.")
            return

        aktif_baru = not self.manager.rooms_by_id[room_id]["aktif"]
        ok, pesan = self.manager.set_room_active(room_id, aktif_baru)

        if not ok:
            self.peringatan(pesan)
            return

        sinkron_status_ruangan(
            self.manager, self.graph, room_id, aktif_baru
        )
        kata = "dibuka" if aktif_baru else "ditutup"
        self.set_status(f"{room_id} {kata}.")
        self.rute_sorot = []
        self.refresh_semua()

    def ambil_pasangan(self):
        a = self.cb_a.get().strip().upper()
        b = self.cb_b.get().strip().upper()

        if not a or not b:
            self.peringatan("Pilih kedua lokasi dulu.")
            return None

        if a == b:
            self.peringatan("Dua lokasi harus berbeda.")
            return None

        return a, b

    def hubungkan(self):
        if self.terkunci():
            return

        pasangan = self.ambil_pasangan()
        if pasangan is None:
            return

        if self.graph.add_edge(*pasangan):
            self.set_status("Koneksi berhasil dibuat.")
            self.refresh_semua()
        else:
            self.peringatan("Salah satu lokasi tidak ditemukan.")

    def tutup_jalur(self):
        if self.terkunci():
            return

        pasangan = self.ambil_pasangan()
        if pasangan is None:
            return

        if self.graph.close_edge(*pasangan):
            self.set_status("Jalur ditutup.")
            self.rute_sorot = []
            self.refresh_semua()
        else:
            self.peringatan("Jalur tidak ditemukan.")

    def buka_jalur(self):
        if self.terkunci():
            return

        pasangan = self.ambil_pasangan()
        if pasangan is None:
            return

        if self.graph.open_edge(*pasangan):
            self.set_status("Jalur dibuka kembali.")
            self.rute_sorot = []
            self.refresh_semua()
        else:
            self.peringatan("Jalur tidak sedang ditutup / tidak ditemukan.")

    # ------------------------------------------------------------
    # TAB: PENGHUNI
    # ------------------------------------------------------------
    def buat_tab_penghuni(self):
        tab = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(tab, text="Penghuni")

        f = ttk.LabelFrame(tab, text="Daftarkan penghuni", padding=6)
        f.pack(fill="x")

        ttk.Label(f, text="ID").grid(row=0, column=0, sticky="w")
        self.ent_id_penghuni = ttk.Entry(f, width=10)
        self.ent_id_penghuni.grid(row=0, column=1, padx=4, pady=2)

        ttk.Label(f, text="Nama").grid(row=0, column=2, sticky="w")
        self.ent_nama_penghuni = ttk.Entry(f, width=16)
        self.ent_nama_penghuni.grid(row=0, column=3, padx=4, pady=2)

        ttk.Label(f, text="Ruangan awal").grid(row=1, column=0, sticky="w")
        self.cb_ruang_awal = self.buat_combo(f, 10)
        self.cb_ruang_awal.grid(row=1, column=1, padx=4, pady=2)

        ttk.Button(
            f, text="Daftarkan", command=self.daftar_penghuni
        ).grid(row=1, column=3, sticky="e", padx=4)

        frame_tabel, self.tree_penghuni = self.buat_tabel(
            tab,
            [("id", "ID"), ("nama", "Nama"),
             ("lokasi", "Lokasi"), ("status", "Status")],
            [60, 110, 80, 130], tinggi=11
        )
        frame_tabel.pack(fill="both", expand=True, pady=6)

        p = ttk.LabelFrame(tab, text="Pindahkan penghuni terpilih", padding=6)
        p.pack(fill="x")

        ttk.Label(p, text="Ke ruangan").pack(side="left")
        self.cb_ruang_baru = self.buat_combo(p, 12)
        self.cb_ruang_baru.pack(side="left", padx=6)
        ttk.Button(
            p, text="Pindahkan", command=self.pindah_penghuni
        ).pack(side="left")

    def daftar_penghuni(self):
        if self.terkunci():
            return

        ok, pesan = self.manager.add_occupant(
            self.ent_id_penghuni.get(),
            self.ent_nama_penghuni.get(),
            self.cb_ruang_awal.get(),
        )

        if not ok:
            self.peringatan(pesan)
            return

        self.ent_id_penghuni.delete(0, "end")
        self.ent_nama_penghuni.delete(0, "end")
        self.set_status(pesan)
        self.refresh_semua()

    def pindah_penghuni(self):
        if self.terkunci():
            return

        occupant_id = self.terpilih(self.tree_penghuni)

        if occupant_id is None:
            self.peringatan("Pilih penghuni di tabel dulu.")
            return

        orang = self.manager.get_occupant(occupant_id)

        if orang is not None and orang["status"] == "Sudah Dievakuasi":
            self.peringatan(
                "Penghuni sudah dievakuasi, lokasi tidak dapat diubah."
            )
            return

        ok, pesan = self.manager.update_occupant_location(
            occupant_id, self.cb_ruang_baru.get()
        )

        if not ok:
            self.peringatan(pesan)
            return

        self.set_status(pesan)
        self.refresh_semua()

    # ------------------------------------------------------------
    # TAB: CARI JALUR
    # ------------------------------------------------------------
    def buat_tab_jalur(self):
        tab = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(tab, text="Cari Jalur")

        baris = ttk.Frame(tab)
        baris.pack(fill="x")

        ttk.Label(baris, text="Lokasi awal").pack(side="left")
        self.cb_start = self.buat_combo(baris, 12)
        self.cb_start.pack(side="left", padx=6)
        ttk.Button(
            baris, text="Cari Jalur", command=self.cari_jalur
        ).pack(side="left")
        ttk.Button(
            baris, text="Hapus sorotan", command=self.hapus_sorotan
        ).pack(side="left", padx=6)

        frame, self.teks_jalur = self.buat_teks(tab, 20)
        frame.pack(fill="both", expand=True, pady=(8, 0))
        self.set_teks(
            self.teks_jalur,
            "Pilih lokasi awal lalu klik Cari Jalur.\n"
            "Rute terpendek akan disorot hijau di denah."
        )

    def cari_jalur(self):
        if self.terkunci():
            return

        start = self.cb_start.get().strip().upper()

        if start not in self.graph.nodes:
            self.peringatan("Pilih lokasi awal yang valid.")
            return

        if self.graph.nodes[start].node_type == "Pintu Keluar":
            self.set_teks(
                self.teks_jalur,
                "Lokasi ini sudah merupakan pintu keluar."
            )
            self.rute_sorot = []
            self.gambar_denah()
            return

        rute = self.graph.find_nearest_exit(start)

        if rute is None:
            self.rute_sorot = []
            self.gambar_denah()
            self.set_teks(
                self.teks_jalur,
                "Tidak ada jalur yang tersedia menuju pintu keluar!"
            )
            self.set_status("Tidak ada jalur keluar dari " + start)
            return

        nama = [self.graph.nodes[n].name for n in rute]
        baris = [
            "[Rute evakuasi terpendek - BFS]",
            "Rute   : " + " -> ".join(rute),
            "Nama   : " + " -> ".join(nama),
            f"Langkah: {len(rute) - 1}",
            "Titik kumpul: " + get_titik_kumpul(rute[-1]),
            "",
            "[Jalur alternatif - Stack/DFS]",
        ]

        alternatif = [
            r for r in self.graph.find_all_routes(start) if r != rute
        ]

        if not alternatif:
            baris.append("Tidak ada jalur alternatif.")
        else:
            for no, jalur in enumerate(alternatif[:5], start=1):
                baris.append(
                    f"{no}. {' -> '.join(jalur)} "
                    f"({len(jalur) - 1} langkah)"
                )
            if len(alternatif) > 5:
                baris.append(
                    f"... dan {len(alternatif) - 5} jalur lainnya."
                )

        self.set_teks(self.teks_jalur, "\n".join(baris))
        self.rute_sorot = rute
        self.gambar_denah()
        self.set_status(f"Rute terpendek dari {start}: {len(rute) - 1} langkah.")

    def hapus_sorotan(self):
        if self.terkunci():
            return

        self.rute_sorot = []
        self.gambar_denah()

    # ------------------------------------------------------------
    # TAB: SIMULASI
    # ------------------------------------------------------------
    def buat_tab_simulasi(self):
        tab = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(tab, text="Simulasi")

        baris = ttk.Frame(tab)
        baris.pack(fill="x")

        self.btn_mulai = ttk.Button(
            baris, text="Mulai Simulasi", command=self.mulai_simulasi
        )
        self.btn_mulai.pack(side="left")

        self.btn_reset = ttk.Button(
            baris, text="Reset Penghuni", command=self.reset_simulasi
        )
        self.btn_reset.pack(side="left", padx=6)

        ttk.Label(
            tab,
            text="Simulasi ini bukan panduan evakuasi untuk gedung nyata.",
            foreground="#64748b"
        ).pack(anchor="w", pady=(6, 0))

        frame, self.teks_sim = self.buat_teks(tab, 22)
        frame.pack(fill="both", expand=True, pady=(6, 0))

    def mulai_simulasi(self):
        if self.sedang_simulasi:
            return

        antrean = EvacuationQueue()

        for orang in self.manager.list_occupants():
            if orang["status"] != "Sudah Dievakuasi":
                antrean.enqueue(orang)

        if antrean.is_empty():
            self.peringatan("Tidak ada penghuni yang perlu dievakuasi.")
            return

        self.antrean = antrean
        self.sedang_simulasi = True
        self.btn_mulai.state(["disabled"])
        self.btn_reset.state(["disabled"])
        self.rute_sorot = []

        self.set_teks(self.teks_sim, "=== ANTREAN EVAKUASI ===")
        nomor = 1
        saat_ini = antrean.front

        while saat_ini is not None:
            p = saat_ini.occupant
            self.tambah_teks(
                self.teks_sim,
                f"{nomor}. {p['id']} - {p['nama']} "
                f"(di {p['ruangan_sekarang']})"
            )
            saat_ini = saat_ini.next
            nomor += 1

        self.tambah_teks(self.teks_sim, "\n--- PROSES ---")
        self.set_status("Simulasi berjalan...")
        self.after(800, self.proses_berikutnya)

    def proses_berikutnya(self):
        if self.antrean.is_empty():
            self.selesai_simulasi()
            return

        orang = self.antrean.dequeue()
        self.manager.set_occupant_status(orang["id"], "Sedang Diproses")
        self.isi_tabel_penghuni()

        asal = orang["ruangan_sekarang"]
        node = self.graph.nodes.get(asal)

        # Sudah berada di pintu keluar
        if node is not None and node.node_type == "Pintu Keluar":
            self.manager.set_occupant_status(
                orang["id"], "Sudah Dievakuasi"
            )
            catatan = f"Sudah berada di pintu keluar {asal}"
            self.log.append(orang["id"], orang["nama"], "Berhasil", catatan)
            self.tambah_teks(
                self.teks_sim, f"[BERHASIL] {orang['nama']}: {catatan}"
            )
            self.refresh_semua()
            self.after(600, self.proses_berikutnya)
            return

        rute = self.graph.find_nearest_exit(asal)

        if rute is None:
            self.manager.set_occupant_status(
                orang["id"], "Belum Dievakuasi"
            )
            catatan = f"Tidak ada jalur keluar dari {asal}"
            self.log.append(orang["id"], orang["nama"], "Gagal", catatan)
            self.tambah_teks(
                self.teks_sim, f"[GAGAL]   {orang['nama']}: {catatan}"
            )
            self.rute_sorot = []
            self.refresh_semua()
            self.after(600, self.proses_berikutnya)
            return

        # Tampilkan rute dulu di denah, baru selesaikan
        self.rute_sorot = rute
        self.gambar_denah()
        self.set_status(f"Mengevakuasi {orang['nama']}...")
        self.after(1200, lambda: self.selesaikan_orang(orang, rute))

    def selesaikan_orang(self, orang, rute):
        self.manager.update_occupant_location(orang["id"], rute[-1])
        self.manager.set_occupant_status(orang["id"], "Sudah Dievakuasi")

        catatan = "Rute: " + " -> ".join(rute)
        self.log.append(orang["id"], orang["nama"], "Berhasil", catatan)
        self.tambah_teks(
            self.teks_sim, f"[BERHASIL] {orang['nama']}: {catatan}"
        )

        self.refresh_semua()
        self.after(600, self.proses_berikutnya)

    def selesai_simulasi(self):
        self.sedang_simulasi = False
        self.antrean = None
        self.rute_sorot = []
        self.btn_mulai.state(["!disabled"])
        self.btn_reset.state(["!disabled"])
        self.tambah_teks(self.teks_sim, "\nSimulasi selesai. Lihat tab Rekap.")
        self.set_status("Simulasi selesai.")
        self.refresh_semua()

    def reset_simulasi(self):
        if self.sedang_simulasi:
            return

        if not messagebox.askyesno(
            "Reset",
            "Kembalikan semua penghuni ke ruangan awal "
            "dan hapus riwayat evakuasi?",
            parent=self
        ):
            return

        for orang in self.manager.list_occupants():
            orang["ruangan_sekarang"] = orang["ruangan_awal"]
            orang["status"] = "Belum Dievakuasi"

        self.log = EvacuationLog()
        self.rute_sorot = []
        self.set_teks(self.teks_sim, "")
        self.set_status("Penghuni dikembalikan ke ruangan awal.")
        self.refresh_semua()

    # ------------------------------------------------------------
    # TAB: REKAP
    # ------------------------------------------------------------
    def buat_tab_rekap(self):
        tab = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(tab, text="Rekap")

        ttk.Button(
            tab, text="Refresh", command=self.refresh_rekap
        ).pack(anchor="w")

        frame, self.teks_rekap = self.buat_teks(tab, 24)
        frame.pack(fill="both", expand=True, pady=(6, 0))

    def refresh_rekap(self):
        daftar = self.manager.list_occupants()
        sudah = [p for p in daftar if p["status"] == "Sudah Dievakuasi"]
        belum = [p for p in daftar if p["status"] != "Sudah Dievakuasi"]

        baris = [
            "=== REKAP EVAKUASI ===",
            f"Total penghuni   : {len(daftar)}",
            f"Sudah dievakuasi : {len(sudah)}",
            f"Belum dievakuasi : {len(belum)}",
        ]

        if sudah:
            baris.append("\nSudah dievakuasi:")
            for p in sudah:
                titik = get_titik_kumpul(p["ruangan_sekarang"])
                baris.append(
                    f"  - {p['id']} {p['nama']} (titik kumpul: {titik})"
                )

        if belum:
            baris.append("\nBelum dievakuasi:")
            for p in belum:
                baris.append(
                    f"  - {p['id']} {p['nama']} (di {p['ruangan_sekarang']})"
                )

        baris.append("\n=== RIWAYAT EVAKUASI ===")

        if self.log.is_empty():
            baris.append("Belum ada riwayat evakuasi.")
        else:
            ringkas = self.log.summary()
            baris.append(
                f"{ringkas['total']} catatan "
                f"({ringkas['berhasil']} berhasil, {ringkas['gagal']} gagal)"
            )

            saat_ini = self.log.head
            nomor = 1

            while saat_ini is not None:
                data = saat_ini.entry
                baris.append(
                    f"{nomor}. {data['occupant_id']} - {data['name']}"
                )
                baris.append(f"   Hasil  : {data['result']}")
                baris.append(f"   Catatan: {data['note']}")
                saat_ini = saat_ini.next
                nomor += 1

        self.set_teks(self.teks_rekap, "\n".join(baris))

    # ------------------------------------------------------------
    # TAB: STRUKTUR (TREE)
    # ------------------------------------------------------------
    def buat_tab_struktur(self):
        tab = ttk.Frame(self.notebook, padding=8)
        self.notebook.add(tab, text="Struktur")

        ttk.Label(
            tab, text="Struktur gedung (Tree): Gedung > Lantai > Lokasi"
        ).pack(anchor="w", pady=(0, 6))

        self.tree_struktur = ttk.Treeview(tab, show="tree")
        self.tree_struktur.pack(fill="both", expand=True)

    def refresh_struktur(self):
        self.tree_struktur.delete(*self.tree_struktur.get_children())

        def tambah(induk, node):
            iid = self.tree_struktur.insert(
                induk, "end", text=node.name, open=True
            )
            for anak in node.children:
                tambah(iid, anak)

        tambah("", bangun_tree(self.manager).root)

    # ------------------------------------------------------------
    # REFRESH
    # ------------------------------------------------------------
    def isi_tabel_ruangan(self):
        pilih = self.terpilih(self.tree_ruangan)
        self.tree_ruangan.delete(*self.tree_ruangan.get_children())

        for r in self.manager.list_rooms():
            self.tree_ruangan.insert(
                "", "end", iid=r["id"],
                values=(
                    r["id"], r["nama"], r["jenis"],
                    "Aktif" if r["aktif"] else "Tertutup"
                )
            )

        if pilih is not None and self.tree_ruangan.exists(pilih):
            self.tree_ruangan.selection_set(pilih)

    def isi_tabel_penghuni(self):
        pilih = self.terpilih(self.tree_penghuni)
        self.tree_penghuni.delete(*self.tree_penghuni.get_children())

        for p in self.manager.list_occupants():
            self.tree_penghuni.insert(
                "", "end", iid=p["id"],
                values=(
                    p["id"], p["nama"],
                    p["ruangan_sekarang"], p["status"]
                )
            )

        if pilih is not None and self.tree_penghuni.exists(pilih):
            self.tree_penghuni.selection_set(pilih)

    def isi_combo(self):
        ids = [r["id"] for r in self.manager.list_rooms()]

        for combo in self.daftar_combo:
            combo["values"] = ids
            if combo.get() not in ids:
                combo.set("")

    def refresh_semua(self):
        self.isi_combo()
        self.isi_tabel_ruangan()
        self.isi_tabel_penghuni()
        self.refresh_struktur()
        self.refresh_rekap()
        self.gambar_denah()

    # ------------------------------------------------------------
    # DENAH (CANVAS)
    # ------------------------------------------------------------
    def posisi_node(self, node_id):
        if node_id not in self.posisi:
            urutan = len(self.posisi) - len(POSISI_DEFAULT)
            x = 75 + 95 * (urutan % 7)
            y = 460 + 40 * (urutan // 7)
            self.posisi[node_id] = (x, y)

        return self.posisi[node_id]

    def gambar_denah(self):
        c = self.canvas
        c.delete("all")

        # Latar lantai
        c.create_rectangle(
            15, 15, 685, 205, fill="#f8fafc", outline="#cbd5e1"
        )
        c.create_text(
            25, 25, text="Lantai 2", anchor="w",
            font=("Arial", 9, "bold"), fill="#64748b"
        )
        c.create_rectangle(
            15, 215, 685, 435, fill="#f8fafc", outline="#cbd5e1"
        )
        c.create_text(
            25, 225, text="Lantai 1", anchor="w",
            font=("Arial", 9, "bold"), fill="#64748b"
        )

        pasangan_rute = {
            frozenset(p)
            for p in zip(self.rute_sorot, self.rute_sorot[1:])
        }

        # Jalur
        for node_id, node in self.graph.nodes.items():
            x1, y1 = self.posisi_node(node_id)

            for tetangga in node.neighbors:
                if node_id >= tetangga:
                    continue

                x2, y2 = self.posisi_node(tetangga)
                sambungan = frozenset([node_id, tetangga])

                if sambungan in pasangan_rute:
                    c.create_line(
                        x1, y1, x2, y2, fill="#16a34a", width=5
                    )
                elif sambungan in self.graph.closed_connections:
                    c.create_line(
                        x1, y1, x2, y2, fill="#dc2626",
                        width=3, dash=(6, 4)
                    )
                else:
                    c.create_line(
                        x1, y1, x2, y2, fill="#6b7280", width=2
                    )

        # Penghuni per lokasi
        penghuni_di = {}
        for p in self.manager.list_occupants():
            penghuni_di.setdefault(p["ruangan_sekarang"], []).append(p)

        # Lokasi
        for node_id, node in self.graph.nodes.items():
            x, y = self.posisi_node(node_id)
            data = self.manager.rooms_by_id.get(node_id, {})
            aktif = data.get("aktif", True)
            di_rute = node_id in self.rute_sorot

            if di_rute:
                outline, lebar = "#16a34a", 3
            elif not aktif:
                outline, lebar = "#dc2626", 3
            else:
                outline, lebar = "#475569", 1

            fill = "#fecaca" if not aktif else WARNA_JENIS.get(
                node.node_type, "#ffffff"
            )

            c.create_rectangle(
                x - 40, y - 15, x + 40, y + 15,
                fill=fill, outline=outline, width=lebar
            )
            c.create_text(
                x, y, text=node_id, font=("Arial", 9, "bold")
            )
            c.create_text(
                x, y + 25, text=node.name,
                font=("Arial", 8), fill="#334155"
            )

            daftar = penghuni_di.get(node_id, [])
            for i, p in enumerate(daftar[:3]):
                selesai = p["status"] == "Sudah Dievakuasi"
                c.create_text(
                    x, y + 38 + 12 * i,
                    text=f"\u25cf {p['nama']}",
                    fill="#15803d" if selesai else "#1d4ed8",
                    font=("Arial", 8)
                )

            if len(daftar) > 3:
                c.create_text(
                    x, y + 38 + 36, text=f"+{len(daftar) - 3} lagi",
                    fill="#64748b", font=("Arial", 8)
                )

        self.gambar_legenda()

    def gambar_legenda(self):
        c = self.canvas
        y = 508

        item = [
            (WARNA_JENIS["Ruangan"], "Ruangan"),
            (WARNA_JENIS["Koridor"], "Koridor"),
            (WARNA_JENIS["Tangga"], "Tangga"),
            (WARNA_JENIS["Pintu Keluar"], "Pintu Keluar"),
            ("#fecaca", "Tertutup"),
        ]

        x = 20
        for warna, teks in item:
            c.create_rectangle(
                x, y - 6, x + 12, y + 6, fill=warna, outline="#475569"
            )
            c.create_text(
                x + 17, y, text=teks, anchor="w", font=("Arial", 8)
            )
            x += 88 if teks != "Pintu Keluar" else 100

        c.create_line(x + 10, y, x + 30, y, fill="#16a34a", width=5)
        c.create_text(
            x + 35, y, text="Rute", anchor="w", font=("Arial", 8)
        )
        x += 85
        c.create_line(
            x, y, x + 20, y, fill="#dc2626", width=3, dash=(6, 4)
        )
        c.create_text(
            x + 25, y, text="Ditutup", anchor="w", font=("Arial", 8)
        )


if __name__ == "__main__":
    AplikasiEvakuasi().mainloop()
