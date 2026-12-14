# Denah gedung sederhana 2 lantai (11 node).
#
# Lantai 2:  R201 --- R202
#             |        |
#           COR-B    COR-C
#             |        |
#           ST-1     ST-2
#
# Lantai 1:  ST-1 --- COR-A --- LOBI --- ST-2
#                    /    \       \
#                 R101  EXIT-A   EXIT-B
#
# Jalur normal dari R201 : R201 -> COR-B -> ST-1 -> COR-A -> EXIT-A
# Jika COR-B/ST-1 ditutup: R201 -> R202 -> COR-C -> ST-2 -> LOBI -> EXIT-B

RUANGAN = [
    # (id, nama, jenis)
    ("R201", "Ruang 201", "Ruangan"),
    ("R202", "Ruang 202", "Ruangan"),
    ("COR-B", "Koridor B", "Koridor"),
    ("COR-C", "Koridor C", "Koridor"),
    ("ST-1", "Tangga 1", "Tangga"),
    ("ST-2", "Tangga 2", "Tangga"),
    ("COR-A", "Koridor A", "Koridor"),
    ("LOBI", "Lobi", "Ruangan"),
    ("R101", "Ruang 101", "Ruangan"),
    ("EXIT-A", "Pintu Keluar A", "Pintu Keluar"),
    ("EXIT-B", "Pintu Keluar B", "Pintu Keluar"),
]

KONEKSI = [
    ("R201", "COR-B"),
    ("R202", "COR-C"),
    ("R201", "R202"),
    ("COR-B", "ST-1"),
    ("COR-C", "ST-2"),
    ("ST-1", "COR-A"),
    ("ST-2", "LOBI"),
    ("COR-A", "R101"),
    ("COR-A", "EXIT-A"),
    ("COR-A", "LOBI"),
    ("LOBI", "EXIT-B"),
]

# Lantai tiap lokasi (dipakai untuk menampilkan Tree gedung).
# Tangga dicatat di Lantai 1; ubah di sini kalau mau dikelompokkan lain.
LANTAI = {
    "R201": "Lantai 2",
    "R202": "Lantai 2",
    "COR-B": "Lantai 2",
    "COR-C": "Lantai 2",
    "ST-1": "Lantai 1",
    "ST-2": "Lantai 1",
    "COR-A": "Lantai 1",
    "LOBI": "Lantai 1",
    "R101": "Lantai 1",
    "EXIT-A": "Lantai 1",
    "EXIT-B": "Lantai 1",
}

# Titik kumpul (Array List). Tiap pintu keluar mengarah ke satu titik kumpul.
TITIK_KUMPUL = [
    {"exit": "EXIT-A", "nama": "Lapangan Utama"},
    {"exit": "EXIT-B", "nama": "Area Parkir Barat"},
]

PENGHUNI_CONTOH = [
    # (id, nama, ruangan awal)
    ("P001", "Andi", "R201"),
    ("P002", "Budi", "R202"),
    ("P003", "Citra", "R101"),
]


def load_default_map(manager, graph):
    """Mengisi BuildingManager DAN Graph dengan data yang sama,
    supaya keduanya selalu sinkron."""
    for room_id, name, room_type in RUANGAN:
        manager.add_room(room_id, name, room_type)
        graph.add_node(room_id, name, room_type)

    for node1, node2 in KONEKSI:
        graph.add_edge(node1, node2)


def load_sample_occupants(manager):
    for occupant_id, name, room_id in PENGHUNI_CONTOH:
        manager.add_occupant(occupant_id, name, room_id)


def get_titik_kumpul(exit_id):
    """Mengembalikan nama titik kumpul untuk sebuah pintu keluar."""
    for titik in TITIK_KUMPUL:
        if titik["exit"] == exit_id:
            return titik["nama"]

    return "-"
