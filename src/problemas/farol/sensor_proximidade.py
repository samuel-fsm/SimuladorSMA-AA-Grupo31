from src.core.sensor import Sensor


class SensorProximidade(Sensor):
    def __init__(self, x, y):
        super().__init__('proximidade')
        self.x = x
        self.y = y
        self.alcance = 10

    def ler(self, ambiente, agente):

        x, y = agente.posicao

        for dist in range(1, self.alcance + 1):
            px = x + (self.x * dist)
            py = y + (self.y * dist)

            check_x = int(round(px))
            check_y = int(round(py))

            posicoes_fora_limites = not (0 <= check_x < ambiente.comprimento_ambiente and 0 <= check_y < ambiente.comprimento_ambiente)

            colidiu = False
            if hasattr(ambiente, 'obstaculos'):
                for obstaculo in ambiente.obstaculos:
                    if obstaculo.posicao == (check_x, check_y):
                        colidiu = True
                        break

            if posicoes_fora_limites or colidiu:
                return 1.0 - ((dist - 1) / self.alcance)

        return 0.0