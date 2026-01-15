import math

from src.core.sensor import Sensor


class SensorLuminosidade(Sensor):
    def __init__(self):
        super().__init__('luminosidade')

    def ler(self, ambiente, agente):
        if not hasattr(ambiente, 'pos_farol'):
            return 0.0

        agente_x, agente_y = agente.posicao
        farol_x, farol_y = ambiente.pos_farol

        distancia = math.sqrt((farol_x - agente_x) ** 2 + (farol_y - agente_y) ** 2)
        if distancia == 0:
            return 1.0

        dx = (farol_x - agente_x) / distancia
        dy = (farol_y - agente_y) / distancia

        passo_verificacao = 0.5
        dist_atual = passo_verificacao

        while dist_atual < distancia:
            check_x = int(round(agente_x + dx * dist_atual))
            check_y = int(round(agente_y + dy * dist_atual))

            if (check_x, check_y) == (farol_x, farol_y):
                break

            if hasattr(ambiente, 'obstaculos'):
                for obstaculo in ambiente.obstaculos:
                    if obstaculo.posicao == (check_x, check_y):
                        return 0.0

            dist_atual += passo_verificacao

        max_luz_dist = 10
        intensidade_luz = max(0.0, 1.0 - (distancia / max_luz_dist))

        return intensidade_luz
