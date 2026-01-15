from src.core.defs import *
from src.core.mundo import Ambiente
from src.problemas.obstaculo import Obstaculo
import math

class AmbienteFarol(Ambiente):
    def __init__(self, comprimento_ambiente = 10, largura_ambiente = 10):
        super().__init__(comprimento_ambiente, largura_ambiente)
        self.pos_farol = (9, 9)
        self.grelha = []
        self.obstaculos = []

        self.adicionar_obstaculo(Obstaculo(5, 4))
        self.adicionar_obstaculo(Obstaculo(6, 4))  # Parede de fundo
        self.adicionar_obstaculo(Obstaculo(4, 5))  # Parede lateral
        self.adicionar_obstaculo(Obstaculo(4, 6))
        self.adicionar_obstaculo(Obstaculo(6, 5))  # Parede lateral

    def adicionar_obstaculo(self, obstaculo):
        if obstaculo.posicao != self.pos_farol and obstaculo.posicao != (0,0):
            self.obstaculos.append(obstaculo)

    def inicia_ambiente(self):
        pass

    def adiciona_agente(self, agente):
        super().adiciona_agente(agente)
        agente.posicao = (0, 0)

    def atualizacao(self):
        pass

    def visualizar(self):
        print("\n" + "=" * 22)
        for y in range(self.largura_ambiente):
            linha = "|"
            for x in range(self.comprimento_ambiente):
                char = "."

                if (x, y) == self.pos_farol:
                    char = "F"

                for agente in self.agentes:
                    if (x, y) == self.pos_agente:
                        char = str(agente.id)

                linha += char + " "
            print(linha + "|")
        print("=" * 22 + "\n")

    def observacaoPara(self, agente):
        leituras = []

        for sensor in agente.sensores:
            valor = sensor.ler(self, agente)
            leituras.append(valor)

        return Observacao(leituras)


    def agir(self, accao, agente):
        """
        Move o agente na grelha (dx, dy).
        """
        terminou = False
        recompensa = 0.0

        x, y = agente.posicao
        novo_x, novo_y = x, y

        if accao.tipo == TipoAccao.MOVER:
            dx = accao.parametros.get('dx', 0)
            dy = accao.parametros.get('dy', 0)
            novo_x += dx
            novo_y += dy

        bateu = any(o.posicao == (novo_x, novo_y) for o in self.obstaculos)

        if bateu or not (0 <= novo_x < self.comprimento_ambiente and 0 <= novo_y < self.largura_ambiente):
            recompensa = -5.0
            novo_x, novo_y = x, y
        else:
            dist_antiga = math.sqrt((x - self.pos_farol[0]) ** 2 + (y - self.pos_farol[1]) ** 2)
            dist_nova = math.sqrt((novo_x - self.pos_farol[0]) ** 2 + (novo_y - self.pos_farol[1]) ** 2)

            agente.posicao = (novo_x, novo_y)

            recompensa = (dist_antiga - dist_nova) * 10

            # Chegou ao Farol?
            if (novo_x, novo_y) == self.pos_farol:
                recompensa += 100.0
                terminou = True
                print(f"!!! Agente {agente.id} CHEGOU AO FAROL !!!")

        return recompensa, terminou
