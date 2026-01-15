import random

from src.evolucao.genoma import Genoma


class Populacao:

    def __init__(self, tamanho_populacao, tamanho_genoma):
        self.tamanho_populacao = tamanho_populacao
        self.tamanho_genoma = tamanho_genoma

        self.individuos = []

        self.fitnesses = []

    def inicializar(self):
        self.individuos = []
        self.fitnesses = []

        for _ in range(self.tamanho_populacao):
            g = Genoma.aleatorio(self.tamanho_genoma)
            self.individuos.append(g)
            self.fitnesses.append(0.0)

    def avaliar(self, fitness_function, geracao=0):
        self.fitnesses = []

        for g in self.individuos:
            f = fitness_function(g, geracao)
            self.fitnesses.append(f)

    def melhor_individuo(self):
        if len(self.individuos) == 0:
            return None, None

        melhor_genoma = self.individuos[0]
        melhor_fitness = self.fitnesses[0]

        for i in range(1, len(self.individuos)):
            if self.fitnesses[i] > melhor_fitness:
                melhor_fitness = self.fitnesses[i]
                melhor_genoma = self.individuos[i]

        return melhor_genoma, melhor_fitness

    def selecionar_elite(self, elite_rate=0.2):
        if len(self.individuos) == 0:
            return []

        num_elite = int(self.tamanho_populacao * elite_rate)
        if num_elite < 1:
            num_elite = 1

        pares = []
        for i in range(len(self.individuos)):
            pares.append((self.fitnesses[i], self.individuos[i]))

        def chave(par):
            return par[0]

        pares.sort(key=chave, reverse=True)

        elites = []
        for i in range(num_elite):
            elites.append(pares[i][1].copiar())

        return elites

    def gerar_nova_geracao(self, elite_rate=0.2, mutation_rate=0.1, mutation_intensidade=0.3):
        elites = self.selecionar_elite(elite_rate)

        nova_pop = []

        for e in elites:
            nova_pop.append(e)

        # gerar filhos
        while len(nova_pop) < self.tamanho_populacao - 1:
            pai1 = self.torneio(k=3)
            pai2 = self.torneio(k=3)

            tries = 0
            while pai1 == pai2 and tries < 5:
                pai2 = self.torneio(k=3)
                tries += 1

            filho = pai1.crossover(pai2)
            filho = filho.mutar(taxa=mutation_rate, intensidade=mutation_intensidade)

            nova_pop.append(filho)

        novo_aleatorio = Genoma.aleatorio(self.tamanho_genoma)
        nova_pop.append(novo_aleatorio)

        self.individuos = nova_pop
        self.fitnesses = [0.0] * self.tamanho_populacao

    def torneio(self, k=3):
        torneio = random.sample(list(zip(self.individuos, self.fitnesses)), k)
        melhor = max(torneio, key=lambda x: x[1])[0]
        return melhor
