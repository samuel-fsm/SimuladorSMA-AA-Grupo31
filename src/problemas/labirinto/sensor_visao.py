from src.core.sensor import Sensor


class SensorVisao(Sensor):
    def __init__(self, x, y):
        super().__init__('visao')
        self.dx = x
        self.dy = y

    def ler(self, ambiente, agente):
        cx, cy = agente.posicao
        distancia = 0

        max_alcance = max(ambiente.comprimento_ambiente, ambiente.largura_ambiente)

        for _ in range(max_alcance):
            cx += self.dx
            cy += self.dy
            distancia += 1

            if not (0 <= cx < ambiente.comprimento_ambiente and
                    0 <= cy < ambiente.largura_ambiente):
                return float(distancia) / max_alcance

            if hasattr(ambiente, 'obstaculos'):
                for obst in ambiente.obstaculos:
                    if obst.posicao == (cx, cy):
                        return float(distancia) / max_alcance

        return 1.0