import random

class Genoma:
    def __init__(self, genes):
        self.genes = genes

    @staticmethod
    def aleatorio(tamanho, minimo=-1.0, maximo=1.0):
        genes = [random.uniform(minimo, maximo) for _ in range(tamanho)]
        return Genoma(genes)

    def copiar(self):
        return Genoma(self.genes[:])

    def mutar(self, taxa=0.1, intensidade=0.3):
        novos_genes = []
        for g in self.genes:
            if random.random() < taxa:
                g = g + random.uniform(-intensidade, intensidade)
            novos_genes.append(g)
        return Genoma(novos_genes)

    def crossover(self, g):

        if len(self.genes) != len(g.genes):
            raise ValueError("Tamanhos diferentes!!!")

        if len(self.genes) < 2:
            return self.copiar()

        ponto = random.randint(1, len(self.genes) - 1)

        genes_filho = self.genes[:ponto] + g.genes[ponto:]
        return Genoma(genes_filho)