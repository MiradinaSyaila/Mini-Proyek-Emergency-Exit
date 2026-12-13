
class LogNode:
    def __init__(self, entry):
        self.entry = entry
        self.next = None


class EvacuationLog:
    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0

    def append(self, occupant_id, name, result, note=""):
        """Menambahkan riwayat ke akhir Linked List."""

        entry = {
            "occupant_id": occupant_id,
            "name": name,
            "result": result,
            "note": note
        }

        new_node = LogNode(entry)

        if self.head is None:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node

        self._size += 1

    def is_empty(self):
        return self.head is None

    def size(self):
        return self._size

    def summary(self):
        """Ringkasan jumlah berhasil / gagal dari seluruh riwayat."""
        berhasil = 0
        gagal = 0

        current = self.head

        while current is not None:
            if current.entry["result"] == "Berhasil":
                berhasil += 1
            else:
                gagal += 1

            current = current.next

        return {
            "total": self._size,
            "berhasil": berhasil,
            "gagal": gagal
        }

    def display(self):
        if self.is_empty():
            print("Belum ada riwayat evakuasi.")
            return

        print("\n=== RIWAYAT EVAKUASI ===")

        current = self.head
        number = 1

        while current is not None:
            data = current.entry

            print(
                f"{number}. {data['occupant_id']} - "
                f"{data['name']}"
            )
            print(f"   Hasil: {data['result']}")
            print(f"   Catatan: {data['note']}")

            current = current.next
            number += 1
