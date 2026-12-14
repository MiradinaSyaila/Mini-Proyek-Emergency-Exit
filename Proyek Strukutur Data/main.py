from gedung import BuildingManager
from gedung.data_gedung import (
    input_nonempty,
    show_rooms,
    show_occupants,
)
from gedung.peta_default import (
    LANTAI,
    load_default_map,
    load_sample_occupants,
    get_titik_kumpul,
)
from struktur import Graph, EvacuationQueue, EvacuationLog, BuildingTree


JENIS_RUANGAN = {
    "1": "Ruangan",
    "2": "Koridor",
    "3": "Tangga",
    "4": "Pintu Keluar",
}


# ---------------------------------------------------------------
# MENU UTAMA
# ---------------------------------------------------------------
def tampilkan_menu():
    print("\n=== EMERGENCY EVACUATION SIMULATOR ===")
    print("1. Kelola Data Bangunan")
    print("2. Kelola Penghuni")
    print("3. Lihat Denah Gedung")
    print("4. Cari Jalur Evakuasi")
    print("5. Jalankan Simulasi")
    print("6. Rekap & Riwayat Evakuasi")
    print("0. Keluar")


# ---------------------------------------------------------------
# HELPER
# ---------------------------------------------------------------
def sinkron_status_ruangan(manager, graph, room_id, aktif):
    """Ruangan ditutup -> semua koneksinya ikut ditutup di graph.
    Ruangan dibuka -> koneksinya dibuka kembali, kecuali ke
    tetangga yang masih tertutup."""
    node = graph.nodes.get(room_id)

    if node is None:
        return

    for tetangga in node.neighbors:
        if aktif:
            data_tetangga = manager.rooms_by_id.get(tetangga)

            if data_tetangga is not None and data_tetangga["aktif"]:
                graph.open_edge(room_id, tetangga)
        else:
            graph.close_edge(room_id, tetangga)


def bangun_tree(manager):
    """Menyusun Tree gedung: Gedung -> Lantai -> Lokasi."""
    tree = BuildingTree("Gedung")
    node_lantai = {}

    for room in manager.list_rooms():
        nama_lantai = LANTAI.get(room["id"], "Belum ditentukan")

        if nama_lantai not in node_lantai:
            node_lantai[nama_lantai] = tree.add_floor(nama_lantai)

        tree.add_room(
            node_lantai[nama_lantai],
            f"{room['id']} - {room['nama']}"
        )

    return tree


def pilih_jenis():
    print("Jenis: 1=Ruangan 2=Koridor 3=Tangga 4=Pintu Keluar")
    pilihan = input("Pilih jenis: ").strip()
    return JENIS_RUANGAN.get(pilihan)


# ---------------------------------------------------------------
# 1. KELOLA DATA BANGUNAN
# ---------------------------------------------------------------
def menu_bangunan(manager, graph):
    while True:
        print("\n--- KELOLA DATA BANGUNAN ---")
        print("1. Tambah ruangan / koridor / tangga / pintu keluar")
        print("2. Tampilkan data ruangan")
        print("3. Ubah status ruangan (aktif/tertutup)")
        print("4. Hubungkan dua lokasi")
        print("5. Tutup jalur antar dua lokasi")
        print("6. Buka kembali jalur antar dua lokasi")
        print("0. Kembali")

        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":
            room_id = input_nonempty("ID lokasi: ").upper()
            name = input_nonempty("Nama lokasi: ")
            jenis = pilih_jenis()

            if jenis is None:
                print("Jenis tidak valid.")
                continue

            ok, pesan = manager.add_room(room_id, name, jenis)
            print(pesan)

            if ok:
                graph.add_node(room_id, name.strip(), jenis)

        elif pilihan == "2":
            show_rooms(manager)

        elif pilihan == "3":
            room_id = input_nonempty("ID lokasi: ").upper()
            status = input("1 = Aktif, 0 = Tertutup: ").strip()

            if status not in ("1", "0"):
                print("Pilihan tidak valid.")
                continue

            aktif = status == "1"
            ok, pesan = manager.set_room_active(room_id, aktif)
            print(pesan)

            if ok:
                sinkron_status_ruangan(manager, graph, room_id, aktif)

        elif pilihan == "4":
            a = input_nonempty("ID lokasi pertama: ").upper()
            b = input_nonempty("ID lokasi kedua: ").upper()

            if a == b:
                print("Tidak bisa menghubungkan lokasi ke dirinya sendiri.")
            elif graph.add_edge(a, b):
                print("Koneksi berhasil dibuat.")
            else:
                print("Salah satu lokasi tidak ditemukan.")

        elif pilihan == "5":
            a = input_nonempty("ID lokasi pertama: ").upper()
            b = input_nonempty("ID lokasi kedua: ").upper()

            if graph.close_edge(a, b):
                print("Jalur ditutup.")
            else:
                print("Jalur tidak ditemukan.")

        elif pilihan == "6":
            a = input_nonempty("ID lokasi pertama: ").upper()
            b = input_nonempty("ID lokasi kedua: ").upper()

            if graph.open_edge(a, b):
                print("Jalur dibuka kembali.")
            else:
                print("Jalur tidak sedang ditutup / tidak ditemukan.")

        elif pilihan == "0":
            break

        else:
            print("Menu tidak tersedia!")


# ---------------------------------------------------------------
# 2. KELOLA PENGHUNI
# ---------------------------------------------------------------
def menu_penghuni(manager):
    while True:
        print("\n--- KELOLA PENGHUNI ---")
        print("1. Daftarkan penghuni")
        print("2. Tampilkan data penghuni")
        print("3. Ubah lokasi penghuni")
        print("0. Kembali")

        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":
            occupant_id = input_nonempty("ID penghuni: ")
            name = input_nonempty("Nama penghuni: ")
            room_id = input_nonempty("ID ruangan awal: ")

            ok, pesan = manager.add_occupant(
                occupant_id, name, room_id
            )
            print(pesan)

        elif pilihan == "2":
            show_occupants(manager)

        elif pilihan == "3":
            occupant_id = input_nonempty("ID penghuni: ")
            orang = manager.get_occupant(occupant_id)

            if orang is not None and orang["status"] == "Sudah Dievakuasi":
                print("Penghuni sudah dievakuasi, lokasi tidak dapat diubah.")
                continue

            room_id = input_nonempty("ID ruangan baru: ")

            ok, pesan = manager.update_occupant_location(
                occupant_id, room_id
            )
            print(pesan)

        elif pilihan == "0":
            break

        else:
            print("Menu tidak tersedia!")


# ---------------------------------------------------------------
# 4. CARI JALUR EVAKUASI
# ---------------------------------------------------------------
def tampilkan_rute(graph, rute):
    nama = [graph.nodes[node_id].name for node_id in rute]
    print("Rute  :", " -> ".join(rute))
    print("Nama  :", " -> ".join(nama))
    print("Langkah:", len(rute) - 1)


def menu_cari_jalur(graph):
    print("\n--- CARI JALUR EVAKUASI ---")
    start = input_nonempty("ID lokasi awal: ").upper()

    if start not in graph.nodes:
        print("Lokasi tidak ditemukan.")
        return

    if graph.nodes[start].node_type == "Pintu Keluar":
        print("Lokasi ini sudah merupakan pintu keluar.")
        return

    rute = graph.find_nearest_exit(start)

    if rute is None:
        print("Tidak ada jalur yang tersedia menuju pintu keluar!")
        return

    print("\n[Rute evakuasi terpendek - BFS]")
    tampilkan_rute(graph, rute)

    # Jalur alternatif hasil penelusuran DFS (Stack), selain rute final
    alternatif = [
        r for r in graph.find_all_routes(start) if r != rute
    ]

    print("\n[Jalur alternatif hasil penelusuran - Stack/DFS]")

    if not alternatif:
        print("Tidak ada jalur alternatif.")
        return

    for nomor, jalur in enumerate(alternatif[:5], start=1):
        print(f"{nomor}. {' -> '.join(jalur)} ({len(jalur) - 1} langkah)")

    if len(alternatif) > 5:
        print(f"... dan {len(alternatif) - 5} jalur lainnya.")


# ---------------------------------------------------------------
# 5. SIMULASI EVAKUASI
# ---------------------------------------------------------------
def jalankan_simulasi(manager, graph, log):
    print("\n--- SIMULASI EVAKUASI ---")
    print("(Simulasi ini bukan panduan evakuasi untuk gedung nyata)")

    antrean = EvacuationQueue()

    # Penghuni yang sudah dievakuasi tidak dimasukkan lagi
    for orang in manager.list_occupants():
        if orang["status"] != "Sudah Dievakuasi":
            antrean.enqueue(orang)

    if antrean.is_empty():
        print("Tidak ada penghuni yang perlu dievakuasi.")
        return

    antrean.display()
    print("\n--- PROSES ---")

    while not antrean.is_empty():
        orang = antrean.dequeue()
        manager.set_occupant_status(orang["id"], "Sedang Diproses")

        asal = orang["ruangan_sekarang"]

        # Penghuni yang sudah berada di pintu keluar langsung selesai
        if graph.nodes[asal].node_type == "Pintu Keluar":
            manager.set_occupant_status(
                orang["id"], "Sudah Dievakuasi"
            )
            catatan = f"Sudah berada di pintu keluar {asal}"
            log.append(orang["id"], orang["nama"], "Berhasil", catatan)
            print(f"[BERHASIL] {orang['nama']}: {catatan}")
            continue

        rute = graph.find_nearest_exit(asal)

        if rute is None:
            manager.set_occupant_status(
                orang["id"], "Belum Dievakuasi"
            )
            catatan = f"Tidak ada jalur keluar dari {asal}"
            log.append(orang["id"], orang["nama"], "Gagal", catatan)
            print(f"[GAGAL]   {orang['nama']}: {catatan}")
        else:
            manager.update_occupant_location(orang["id"], rute[-1])
            manager.set_occupant_status(
                orang["id"], "Sudah Dievakuasi"
            )
            catatan = "Rute: " + " -> ".join(rute)
            log.append(orang["id"], orang["nama"], "Berhasil", catatan)
            print(f"[BERHASIL] {orang['nama']}: {catatan}")

    tampilkan_rekap(manager, log)


# ---------------------------------------------------------------
# 6. REKAP & RIWAYAT
# ---------------------------------------------------------------
def tampilkan_rekap(manager, log=None):
    daftar = manager.list_occupants()

    sudah = [p for p in daftar if p["status"] == "Sudah Dievakuasi"]
    belum = [p for p in daftar if p["status"] != "Sudah Dievakuasi"]

    print("\n=== REKAP EVAKUASI ===")
    print(f"Total penghuni    : {len(daftar)}")
    print(f"Sudah dievakuasi  : {len(sudah)}")
    print(f"Belum dievakuasi  : {len(belum)}")

    if sudah:
        print("Daftar sudah dievakuasi:")
        for p in sudah:
            titik = get_titik_kumpul(p["ruangan_sekarang"])
            print(
                f"  - {p['id']} {p['nama']} "
                f"(titik kumpul: {titik})"
            )

    if belum:
        print("Daftar belum dievakuasi:")
        for p in belum:
            print(
                f"  - {p['id']} {p['nama']} "
                f"(di {p['ruangan_sekarang']})"
            )

    if log is not None and not log.is_empty():
        ringkas = log.summary()
        print(
            f"Log simulasi      : {ringkas['total']} catatan "
            f"({ringkas['berhasil']} berhasil, "
            f"{ringkas['gagal']} gagal)"
        )


def menu_rekap(manager, log):
    if not manager.list_occupants():
        print("Belum ada data penghuni.")
        return

    tampilkan_rekap(manager, log)
    log.display()


# ---------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------
def main():
    manager = BuildingManager()
    graph = Graph()
    log = EvacuationLog()

    # Operator memuat denah sederhana + contoh penghuni
    load_default_map(manager, graph)
    load_sample_occupants(manager)

    while True:
        tampilkan_menu()
        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":
            menu_bangunan(manager, graph)

        elif pilihan == "2":
            menu_penghuni(manager)

        elif pilihan == "3":
            print("\n=== STRUKTUR GEDUNG (TREE) ===")
            bangun_tree(manager).display()
            graph.display_graph()

        elif pilihan == "4":
            menu_cari_jalur(graph)

        elif pilihan == "5":
            jalankan_simulasi(manager, graph, log)

        elif pilihan == "6":
            menu_rekap(manager, log)

        elif pilihan == "0":
            print("Program selesai.")
            break

        else:
            print("Pilihan tidak valid.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram dihentikan. Terima kasih!")
