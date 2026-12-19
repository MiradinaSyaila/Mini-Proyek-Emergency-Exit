# Emergency Evacuation Simulator

Simulasi evakuasi darurat sebuah gedung, dibuat dengan Python. Program mencari rute tercepat dari lokasi penghuni menuju pintu keluar terdekat, dan otomatis mencari rute lain kalau ada jalur atau ruangan yang ditutup.

Tersedia dua antarmuka:

- **Terminal** (`main.py`): menu berbasis teks.
- **GUI** (`gui.py`): tampilan Tkinter dengan denah gedung yang bisa dilihat langsung.

> Ini hanya simulasi untuk tugas kuliah, bukan panduan evakuasi untuk gedung nyata.

---

## Fitur

- Kelola data bangunan: tambah ruangan, koridor, tangga, dan pintu keluar.
- Ubah status ruangan (aktif / tertutup). Menutup ruangan otomatis menutup semua jalur yang terhubung ke ruangan itu.
- Hubungkan lokasi, tutup jalur, dan buka kembali jalur antar dua lokasi.
- Daftarkan penghuni dan pindahkan lokasinya.
- Cari rute evakuasi terpendek ke pintu keluar terdekat, plus jalur alternatif.
- Simulasi evakuasi: penghuni diproses satu per satu sesuai antrean.
- Rekap hasil dan riwayat evakuasi (berhasil / gagal), lengkap dengan titik kumpul.
- Tampilan struktur gedung (Gedung > Lantai > Lokasi).

## Struktur Data yang Dipakai

| Struktur data | Dipakai untuk | File |
|---|---|---|
| Array List | Daftar ruangan, daftar penghuni, daftar titik kumpul | `gedung/data_gedung.py`, `gedung/peta_default.py` |
| Dictionary | Pencarian ruangan dan penghuni berdasarkan ID | `gedung/data_gedung.py` |
| Graph + BFS | Menyimpan koneksi antar lokasi dan mencari rute terpendek | `struktur/graph.py`, `gedung/node.py` |
| Stack (DFS) | Menelusuri semua jalur alternatif menuju pintu keluar | `struktur/stack.py`, `struktur/graph.py` |
| Queue (Linked List) | Antrean penghuni yang akan dievakuasi | `struktur/evac_queue.py` |
| Linked List | Riwayat hasil evakuasi | `struktur/linked_List.py` |
| Tree | Struktur gedung per lantai | `struktur/tree.py` |

## Struktur Folder

```
project/
├── main.py              # versi terminal
├── gui.py               # versi GUI (Tkinter)
├── gedung/
│   ├── __init__.py
│   ├── node.py          # kelas Node (satu lokasi di graph)
│   ├── data_gedung.py   # BuildingManager: data ruangan & penghuni
│   └── peta_default.py  # denah bawaan, penghuni contoh, titik kumpul
└── struktur/
    ├── __init__.py
    ├── graph.py         # Graph, BFS, DFS
    ├── stack.py         # Stack
    ├── evac_queue.py    # EvacuationQueue
    ├── linked_List.py   # EvacuationLog
    └── tree.py          # BuildingTree
```

## Denah Bawaan

Gedung sederhana 2 lantai dengan 11 lokasi:

```
Lantai 2:  R201 --- R202
            |        |
          COR-B    COR-C
            |        |
          ST-1     ST-2

Lantai 1:  ST-1 --- COR-A --- LOBI --- ST-2
                   /    \       \
                R101  EXIT-A   EXIT-B
```

- Jalur normal dari R201: `R201 -> COR-B -> ST-1 -> COR-A -> EXIT-A`
- Kalau COR-B atau ST-1 ditutup: `R201 -> R202 -> COR-C -> ST-2 -> LOBI -> EXIT-B`

Titik kumpul: EXIT-A menuju Lapangan Utama, EXIT-B menuju Area Parkir Barat.

Penghuni contoh: Andi (R201), Budi (R202), Citra (R101).

## Kebutuhan

- Python 3
- Tkinter (hanya untuk `gui.py`). Biasanya sudah ikut terpasang bersama Python di Windows dan macOS. Di Linux:

  ```bash
  sudo apt install python3-tk
  ```

Tidak ada library tambahan yang perlu di-install.

## Cara Menjalankan

Jalankan dari folder yang berisi `main.py` dan `gui.py`.

**Versi terminal:**

```bash
python main.py
```

**Versi GUI:**

```bash
python gui.py
```

> `gui.py` mengimpor beberapa fungsi dari `main.py`, jadi kedua file harus berada di folder yang sama.

## Cara Pakai GUI

Denah gedung selalu tampil di sebelah kiri. Panel di sebelah kanan punya 6 tab:

| Tab | Fungsi |
|---|---|
| Bangunan | Tambah lokasi, aktifkan/tutup lokasi terpilih, hubungkan/tutup/buka jalur |
| Penghuni | Daftarkan penghuni baru, pindahkan penghuni terpilih ke ruangan lain |
| Cari Jalur | Pilih lokasi awal, lihat rute terpendek dan jalur alternatif |
| Simulasi | Jalankan simulasi evakuasi, atau reset penghuni ke ruangan awal |
| Rekap | Ringkasan evakuasi dan riwayat lengkap |
| Struktur | Tree gedung (Gedung > Lantai > Lokasi) |

Arti warna di denah:

- Kotak biru: ruangan, abu-abu: koridor, kuning: tangga, hijau: pintu keluar, merah muda: lokasi tertutup.
- Garis hijau tebal: rute yang sedang disorot.
- Garis merah putus-putus: jalur yang ditutup.
- Titik biru dan nama: penghuni yang belum dievakuasi. Titik hijau: penghuni yang sudah sampai di pintu keluar.

Lokasi baru yang ditambahkan lewat GUI otomatis diletakkan di baris bawah denah.

### Contoh alur

1. Buka tab **Bangunan**, pilih `COR-B`, klik **Aktifkan / Tutup lokasi terpilih**.
2. Buka tab **Cari Jalur**, pilih `R201`, klik **Cari Jalur**. Rute hijau sekarang memutar lewat `R202`, `COR-C`, `ST-2`, `LOBI`, lalu `EXIT-B`.
3. Buka tab **Simulasi**, klik **Mulai Simulasi** dan lihat penghuni dievakuasi satu per satu.
4. Buka tab **Rekap** untuk melihat hasil dan riwayatnya.

## Cara Kerja Singkat

1. `BuildingManager` dan `Graph` diisi dengan data yang sama lewat `load_default_map()`, jadi keduanya selalu sinkron.
2. Saat simulasi dimulai, semua penghuni yang belum dievakuasi dimasukkan ke `EvacuationQueue`.
3. Tiap penghuni di-`dequeue`, lalu `Graph.find_nearest_exit()` menjalankan BFS ke setiap pintu keluar dan memilih rute terpendek.
4. Kalau rute ada, lokasi penghuni dipindah ke pintu keluar dan statusnya menjadi `Sudah Dievakuasi`. Kalau tidak ada, statusnya kembali `Belum Dievakuasi` dan dicatat sebagai gagal.
5. Setiap hasil ditambahkan ke `EvacuationLog` (Linked List) untuk ditampilkan di rekap.
