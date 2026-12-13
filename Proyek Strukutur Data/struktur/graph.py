
from collections import deque
from gedung import Node
from .stack import Stack


class Graph:
    def __init__(self):
        self.nodes = {}
        self.closed_connections = set()

    # Menambahkan lokasi
    def add_node(self, node_id, name, node_type):
        if node_id in self.nodes:
            return False

        self.nodes[node_id] = Node(
            node_id, name, node_type
        )
        return True

    # Menambahkan ruangan
    def add_room(self, room_id, name):
        return self.add_node(room_id, name, "Ruangan")

    # Menambahkan koridor
    def add_corridor(self, corridor_id, name):
        return self.add_node(corridor_id, name, "Koridor")

    # Menambahkan tangga
    def add_stair(self, stair_id, name):
        return self.add_node(stair_id, name, "Tangga")

    # Menambahkan pintu keluar
    def add_exit(self, exit_id, name):
        return self.add_node(exit_id, name, "Pintu Keluar")

    # Menghubungkan dua lokasi
    def add_edge(self, node1, node2):
        if node1 not in self.nodes or node2 not in self.nodes:
            return False

        self.nodes[node1].add_neighbor(node2)
        self.nodes[node2].add_neighbor(node1)

        self.closed_connections.discard(
            frozenset([node1, node2])
        )

        return True

    # Menutup koneksi dalam simulasi
    def close_edge(self, node1, node2):
        if node1 not in self.nodes or node2 not in self.nodes:
            return False

        if node2 not in self.nodes[node1].neighbors:
            return False

        self.closed_connections.add(
            frozenset([node1, node2])
        )

        return True

    # Membuka kembali koneksi
    def open_edge(self, node1, node2):
        connection = frozenset([node1, node2])

        if connection not in self.closed_connections:
            return False

        self.closed_connections.remove(connection)
        return True

    # Mendapatkan lokasi yang terhubung
    def get_neighbors(self, node_id):
        if node_id not in self.nodes:
            return []

        result = []

        for neighbor in self.nodes[node_id].neighbors:
            connection = frozenset([node_id, neighbor])

            if connection not in self.closed_connections:
                result.append(neighbor)

        return result

    # Mencari jalur menggunakan BFS
    def bfs(self, start_id, destination_id):
        if start_id not in self.nodes:
            return None

        if destination_id not in self.nodes:
            return None

        queue = deque([[start_id]])
        visited = {start_id}

        while queue:
            path = queue.popleft()
            current = path[-1]

            if current == destination_id:
                return path

            for neighbor in self.get_neighbors(current):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(path + [neighbor])

        return None

    # Mencari pintu keluar terdekat
    def find_nearest_exit(self, start_id):
        if start_id not in self.nodes:
            return None

        exits = [
            node_id
            for node_id, node in self.nodes.items()
            if node.node_type == "Pintu Keluar"
        ]

        routes = []

        for exit_id in exits:
            route = self.bfs(start_id, exit_id)

            if route:
                routes.append(route)

        if not routes:
            return None

        return min(routes, key=len)

    # Mencari SEMUA jalur menuju pintu keluar menggunakan DFS + Stack
    # (penelusuran / alternatif, berbeda dari rute final hasil BFS)
    def find_all_routes(self, start_id):
        if start_id not in self.nodes:
            return []

        stack = Stack()
        stack.push((start_id, [start_id]))

        routes = []

        while not stack.is_empty():
            current, path = stack.pop()

            # Pintu keluar adalah ujung jalur, tidak diteruskan lagi
            if self.nodes[current].node_type == "Pintu Keluar":
                routes.append(path)
                continue

            # Dibalik agar urutan penelusuran mengikuti urutan tetangga
            for neighbor in reversed(self.get_neighbors(current)):
                # Hindari memutar kembali ke node yang sudah dilewati
                if neighbor not in path:
                    stack.push((neighbor, path + [neighbor]))

        routes.sort(key=len)
        return routes

    # Menampilkan seluruh koneksi
    def display_graph(self):
        print("\n=== GRAPH GEDUNG ===")

        for node_id, node in self.nodes.items():
            neighbors = self.get_neighbors(node_id)

            print(f"\n{node_id}: {node.name}")
            print("Terhubung:", neighbors)
