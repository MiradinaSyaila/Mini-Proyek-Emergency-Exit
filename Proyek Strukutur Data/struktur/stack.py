
class Stack:
    def __init__(self):
        self.items = []

    # Menambahkan data
    def push(self, item):
        self.items.append(item)

    # Mengambil data terakhir
    def pop(self):
        if self.is_empty():
            return None

        return self.items.pop()

    # Melihat data paling atas
    def peek(self):
        if self.is_empty():
            return None

        return self.items[-1]

    # Memeriksa apakah Stack kosong
    def is_empty(self):
        return len(self.items) == 0

    # Menghitung jumlah data
    def size(self):
        return len(self.items)

    # Menampilkan isi Stack
    def display(self):
        print("Isi Stack:", self.items)
