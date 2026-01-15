from src.core.defs import *
from src.core.mundo import Ambiente
from src.problemas.obstaculo import Obstaculo
import math

class AmbienteLabirinto(Ambiente):
    def __init__(self, comprimento_ambiente=10, largura_ambiente=10):
        super().__init__(comprimento_ambiente, largura_ambiente)
        self.pos_porta = (9, 9)
        self.obstaculos = []
        self.construir_labirinto()

    def construir_labirinto(self):
        self.obstaculos.append(Obstaculo(1,5))
        self.obstaculos.append(Obstaculo(1,6))
        # self.obstaculos.append(Obstaculo(1,7))
        # self.obstaculos.append(Obstaculo(2,9))
        self.obstaculos.append(Obstaculo(3,1))
        self.obstaculos.append(Obstaculo(3,2))
        self.obstaculos.append(Obstaculo(3,3))
        self.obstaculos.append(Obstaculo(3,8))
        self.obstaculos.append(Obstaculo(3,9))
        self.obstaculos.append(Obstaculo(4,6))
        self.obstaculos.append(Obstaculo(5,0))
        self.obstaculos.append(Obstaculo(5,1))
        self.obstaculos.append(Obstaculo(5,2))
        self.obstaculos.append(Obstaculo(5,3))
        self.obstaculos.append(Obstaculo(5,4))
        self.obstaculos.append(Obstaculo(5,6))
        self.obstaculos.append(Obstaculo(5,7))
        self.obstaculos.append(Obstaculo(5,8))
        self.obstaculos.append(Obstaculo(5,9))
        self.obstaculos.append(Obstaculo(6,1))
        self.obstaculos.append(Obstaculo(6,9))
        self.obstaculos.append(Obstaculo(7,2))
        self.obstaculos.append(Obstaculo(7,3))
        self.obstaculos.append(Obstaculo(7,8))
        self.obstaculos.append(Obstaculo(7,9))
        self.obstaculos.append(Obstaculo(8,1))
        self.obstaculos.append(Obstaculo(8,4))

    def inicia_ambiente(self):
        pass

    def atualizacao(self):
        pass

    def observacaoPara(self, agente):
        if hasattr(agente, 'q_table'):
            return Observacao(agente.posicao)

        else:
            leituras = []

            for sensor in agente.sensores:
                valor = sensor.ler(self, agente)
                leituras.append(valor)

            x_norm = agente.posicao[0] / self.comprimento_ambiente
            y_norm = agente.posicao[1] / self.largura_ambiente

            leituras.append(x_norm)
            leituras.append(y_norm)

            return Observacao(leituras)

    def agir(self, accao, agente):
        recompensa = -0.1
        terminou = False

        x, y = agente.posicao
        novo_x, novo_y = x, y

        if accao.tipo == TipoAccao.MOVER:
            dx = accao.parametros.get('dx', 0)
            dy = accao.parametros.get('dy', 0)
            novo_x += dx
            novo_y += dy

        if (novo_x, novo_y) == self.pos_porta:
            recompensa = 100.0
            terminou = True
            agente.posicao = (-1000, -1000)
            return recompensa, terminou

        bateu_agente = False
        saiu_limites = not (0 <= novo_x < self.comprimento_ambiente and 0 <= novo_y < self.largura_ambiente)
        colidiu = any(o.posicao == (novo_x, novo_y) for o in self.obstaculos)

        if saiu_limites or colidiu or bateu_agente:  # bateu_agente será sempre False agora
            recompensa = -2.0
            novo_x, novo_y = x, y
        else:
            agente.posicao = (novo_x, novo_y)

        return recompensa, terminou