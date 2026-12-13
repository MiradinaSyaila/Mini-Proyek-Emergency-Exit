class QueueNode:
    def __init__(self, occupant):
        self.occupant = occupant
        self.next = None


class EvacuationQueue:
    def __init__(self):
        self.front = None
        self.rear = None
        self._size = 0

    def enqueue(self, occupant):
        """Menambahkan penghuni ke belakang antrean."""
        new_node = QueueNode(occupant)

        if self.is_empty():
            self.front = new_node
            self.rear = new_node
        else:
            self.rear.next = new_node
            self.rear = new_node

        self._size += 1
        return True

    def dequeue(self):
        """Mengambil penghuni dari depan antrean."""
        if self.is_empty():
            return None

        removed = self.front
        self.front = self.front.next

        if self.front is None:
            self.rear = None

        self._size -= 1
        return removed.occupant

    def peek(self):
        """Melihat penghuni paling depan tanpa menghapusnya."""
        if self.is_empty():
            return None

        return self.front.occupant

    def is_empty(self):
        return self.front is None

    def size(self):
        return self._size

    def display(self):
        if self.is_empty():
            print("Antrean masih kosong.")
            return

        print("\n=== ANTREAN EVAKUASI ===")

        current = self.front
        number = 1

        while current is not None:
            # Penghuni disimpan sebagai dictionary dari BuildingManager
            person = current.occupant

            print(
                f"{number}. {person['id']} - "
                f"{person['nama']} "
                f"(di {person['ruangan_sekarang']})"
            )

            current = current.next
            number += 1
