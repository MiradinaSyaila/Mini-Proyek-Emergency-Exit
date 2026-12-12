from gedung.data_gedung import BuildingModule
from struktur import Graph


def tampilkan_menu():
    print("\n=== EMERGENCY EVACUATION SIMULATOR ===")
    print("1. Kelola Data Bangunan")
    print("2. Kelola Penghuni")
    print("3. Lihat Denah Gedung")
    print("4. Cari Jalur Evakuasi")
    print("5. Jalankan Simulasi")
    print("0. Keluar")


def main():
    # Inisialisasi objek utama
    building_manager = data_gedung.BuildingManager()
    building_graph = Graph()

    while True:
        tampilkan_menu()
        pilihan = input("Pilih menu: ")

        if pilihan == "1":
            print("Menu Data Bangunan")

        elif pilihan == "2":
            print("Menu Data Penghuni")

        elif pilihan == "3":
            building_graph.display_graph()

        elif pilihan == "4":
            print("Menu Pencarian Jalur Evakuasi")

        elif pilihan == "5":
            print("Menu Simulasi Evakuasi")

        elif pilihan == "0":
            print("Program selesai.")
            break

        else:
            print("Pilihan tidak valid.")


if __name__ == "__main__":
    main()