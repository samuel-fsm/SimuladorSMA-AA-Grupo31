import math

class Posicao:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"({self.x}, {self.y})"

    def distancia(self, outra_pos):
        return math.sqrt((self.x - outra_pos.x) ** 2 + (self.y - outra_pos.y) ** 2)