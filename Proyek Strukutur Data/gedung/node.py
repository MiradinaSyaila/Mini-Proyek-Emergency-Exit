
class Node:
    def __init__(self, node_id, name, node_type):
        self.node_id = node_id
        self.name = name
        self.node_type = node_type
        self.neighbors = []

    def add_neighbor(self, neighbor):
        if neighbor not in self.neighbors:
            self.neighbors.append(neighbor)

    def remove_neighbor(self, neighbor):
        if neighbor in self.neighbors:
            self.neighbors.remove(neighbor)

    def __str__(self):
        return f"{self.node_id} - {self.name} ({self.node_type})"
