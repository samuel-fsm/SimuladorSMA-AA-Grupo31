import random
import copy
import math

from src.problemas.labirinto.ambiente_labirinto import AmbienteLabirinto
from src.problemas.farol.ambiente_farol import AmbienteFarol
from src.agentes.agente_evolutivo import AgenteEvolutivo
from src.agentes.rede_neuronal import RedeNeuronal
from src.problemas.labirinto.sensor_visao import SensorVisao
from src.problemas.farol.sensor_proximidade import SensorProximidade
from src.problemas.farol.sensor_luminosidade import SensorLuminosidade


class AlgoritmoGenetico:
    def __init__(self, tamanho_populacao=50, taxa_mutacao=0.05, num_hidden=10, max_passos=100,
                 tipo_ambiente="LABIRINTO"):
        self.tamanho_populacao = tamanho_populacao
        self.taxa_mutacao = taxa_mutacao
        self.max_passos = max_passos
        self.tipo_ambiente = tipo_ambiente
        self.geracao = 0
        self.populacao = []

        if self.tipo_ambiente == "LABIRINTO":
            self.n_inputs = 6
        else:
            self.n_inputs = 5

        self.n_outputs = 4

        self.n_hidden = num_hidden

        self.tamanho_genoma = RedeNeuronal.tamanho_genoma(
            self.n_inputs, self.n_hidden, self.n_outputs
        )

        self.arquivo_novidade = []
        self.limite_arquivo = 500
        self.k_vizinhos = 15
        self.limiar_entrada_arquivo = 1.0

        self.melhor_genoma_global = None
        self.melhor_fitness_global = -float('inf')

    def _criar_agente_vazio(self, id_agente, genoma, env):
        rede = RedeNeuronal(genoma, self.n_inputs, self.n_hidden, self.n_outputs)
        agente = AgenteEvolutivo(id_agente, env, genoma, rede)
        return agente

    def criar_populacao_inicial(self):
        self.populacao = []
        for i in range(self.tamanho_populacao):
            genoma = [random.uniform(-1, 1) for _ in range(self.tamanho_genoma)]

            if self.tipo_ambiente == "LABIRINTO":
                env = AmbienteLabirinto()
            else:
                env = AmbienteFarol()

            agente = self._criar_agente_vazio(i, genoma, env)
            self.populacao.append(agente)

    def calcular_distancia(self, pos1, pos2):
        if pos1 is None or pos2 is None: return 1000.0
        return math.sqrt((pos1[0] - pos2[0]) ** 2 + (pos1[1] - pos2[1]) ** 2)

    def calcular_score_novidade(self, agente):
        pos_agente = agente.recompensa_novidade
        if pos_agente is None: return 0.0

        distancias = []

        for outro in self.populacao:
            if outro is not agente and outro.recompensa_novidade is not None:
                distancias.append(self.calcular_distancia(pos_agente, outro.recompensa_novidade))

        for pos_arq in self.arquivo_novidade:
            distancias.append(self.calcular_distancia(pos_agente, pos_arq))

        distancias.sort()

        vizinhos_k = distancias[:self.k_vizinhos]
        if len(vizinhos_k) == 0: return 0.0
        return sum(vizinhos_k) / len(vizinhos_k)

    def avaliar_populacao(self):
        melhor_fitness_geracao = -float('inf')
        melhores_passos_geracao = self.max_passos

        for i, agente_lider in enumerate(self.populacao):
            genoma = agente_lider.genoma
            rede = agente_lider.rede_neuronal

            if self.tipo_ambiente == "LABIRINTO":
                env = AmbienteLabirinto()

                d1 = AgenteEvolutivo(1, env, genoma, rede)
                d1.posicao = (0, 0)

                d2 = AgenteEvolutivo(2, env, genoma, rede)
                d2.posicao = (0, 9)

                equipa = [d1, d2]

                for d in equipa:
                    d.instala(SensorVisao(0, -1))
                    d.instala(SensorVisao(0, 1))
                    d.instala(SensorVisao(1, 0))
                    d.instala(SensorVisao(-1, 0))
                    d.ultima_observacao = env.observacaoPara(d)
                env.agentes = equipa
            else:
                env = AmbienteFarol()

                d1 = AgenteEvolutivo(1, env, genoma, rede)
                d1.posicao = (0, 0)
                equipa = [d1]

                d1.instala(SensorProximidade(0, -1))
                d1.instala(SensorProximidade(0, 1))
                d1.instala(SensorProximidade(-1, 0))
                d1.instala(SensorProximidade(1, 0))
                d1.instala(SensorLuminosidade())

                d1.ultima_observacao = env.observacaoPara(d1)
                env.agentes = equipa

            passos = 0
            agentes_que_sairam_ids = set()
            recompensa_acumulada_equipa = 0

            while passos < self.max_passos:
                if len(agentes_que_sairam_ids) == len(env.agentes):
                    break

                for drone in env.agentes:
                    if drone.id in agentes_que_sairam_ids:
                        continue

                    acao = drone.age()
                    recompensa, fim_drone = env.agir(acao, drone)
                    recompensa_acumulada_equipa += recompensa

                    if self.tipo_ambiente == "LABIRINTO":
                        if drone.posicao == (9, 9) or drone.posicao == (-1000, -1000):
                            if drone.id not in agentes_que_sairam_ids:
                                agentes_que_sairam_ids.add(drone.id)
                                recompensa_acumulada_equipa += 2000.0
                                agente_lider.recompensa_novidade = (9, 9)
                                drone.posicao = (-1000, -1000)

                    drone.ultima_observacao = env.observacaoPara(drone)
                passos += 1

            chegadas = len(agentes_que_sairam_ids)
            total_agentes = len(env.agentes)

            # Novidade baseada na posição final
            if not agente_lider.recompensa_novidade:
                if env.agentes:
                    agente_lider.recompensa_novidade = env.agentes[0].posicao
                else:
                    agente_lider.recompensa_novidade = (0, 0)

            if chegadas < total_agentes:
                fit = -2000.0 + recompensa_acumulada_equipa
                agente_lider.fitness = fit
            else:
                agente_lider.fitness = 5000.0 + (self.max_passos - passos) * 10
                agente_lider.recompensa_novidade = (9, 9)

            if agente_lider.fitness > melhor_fitness_geracao:
                melhor_fitness_geracao = agente_lider.fitness
                melhores_passos_geracao = passos

            if agente_lider.fitness > self.melhor_fitness_global:
                self.melhor_fitness_global = agente_lider.fitness
                self.melhor_genoma_global = copy.deepcopy(agente_lider.genoma)

        PESO_FIT = 0.2
        PESO_NOV = 0.8

        todos_fitness = [a.fitness for a in self.populacao]

        todos_novidade = []
        for agente in self.populacao:
            novidade = self.calcular_score_novidade(agente)
            agente.score_novidade_bruto = novidade
            todos_novidade.append(novidade)

            if novidade > self.limiar_entrada_arquivo:
                if len(self.arquivo_novidade) < self.limite_arquivo:
                    self.arquivo_novidade.append(agente.recompensa_novidade)
                else:
                    self.arquivo_novidade[random.randint(0, self.limite_arquivo - 1)] = agente.recompensa_novidade

        min_f, max_f = min(todos_fitness), max(todos_fitness)
        min_n, max_n = min(todos_novidade), max(todos_novidade)
        rng_f = max_f - min_f if max_f != min_f else 1.0
        rng_n = max_n - min_n if max_n != min_n else 1.0

        for i, agente in enumerate(self.populacao):
            fn = (agente.fitness - min_f) / rng_f
            nn = (agente.score_novidade_bruto - min_n) / rng_n
            agente.fitness_final = (fn * PESO_FIT) + (nn * PESO_NOV)

        return melhor_fitness_geracao, melhores_passos_geracao

    def selecao_torneio(self, k=3):
        candidatos = random.sample(self.populacao, k)
        return max(candidatos, key=lambda a: a.fitness_final).genoma

    def cruzamento(self, pai1, pai2):
        ponto = random.randint(1, self.tamanho_genoma - 1)
        return pai1[:ponto] + pai2[ponto:]

    def mutacao(self, genoma):
        novo = genoma[:]
        for i in range(len(novo)):
            if random.random() < self.taxa_mutacao:
                novo[i] = max(-3, min(3, novo[i] + random.uniform(-0.5, 0.5)))
        return novo

    def proxima_geracao(self):
        nova_pop_genomas = []

        melhor_agente = max(self.populacao, key=lambda a: a.fitness_final)
        nova_pop_genomas.append(copy.deepcopy(melhor_agente.genoma))

        while len(nova_pop_genomas) < self.tamanho_populacao:
            pai1 = self.selecao_torneio()
            pai2 = self.selecao_torneio()
            filho = self.cruzamento(pai1, pai2)
            filho = self.mutacao(filho)
            nova_pop_genomas.append(filho)

        self.populacao = []
        for i, genoma in enumerate(nova_pop_genomas):
            if self.tipo_ambiente == "LABIRINTO":
                env = AmbienteLabirinto()
            else:
                env = AmbienteFarol()
            self.populacao.append(self._criar_agente_vazio(i, genoma, env))

        self.geracao += 1