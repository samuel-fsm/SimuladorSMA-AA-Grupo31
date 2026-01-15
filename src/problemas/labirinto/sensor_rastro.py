from src.core.sensor import Sensor

class SensorRastro(Sensor):
    def __init__(self, x, y):
        super().__init__('rastro')
        self.dx = x
        self.dy = y

    def ler(self, ambiente, agente):
        cx = int(agente.posicao[0] + self.dx)
        cy = int(agente.posicao[1] + self.dy)

        if 0 <= cx < ambiente.comprimento_ambiente and 0 <= cy < ambiente.largura_ambiente:
            if hasattr(ambiente, 'mapa_rastros'):
                return float(ambiente.mapa_rastros[cx][cy])
        return 0.0