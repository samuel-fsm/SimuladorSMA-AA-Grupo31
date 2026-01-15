from abc import ABC, abstractmethod

class Agente(ABC):
    def __init__(self, id_agente, ambiente):
        super().__init__()
        self.id = id_agente
        self.ambiente = ambiente
        self.sensores = []
        self.recompensa_acumulada = 0.0
        self.ativo = True

        self.ultima_observacao = None
        self.ultima_accao = None

        self.posicao = (0, 0)

    def observacao(self, obs):
        self.ultima_observacao = obs

    @abstractmethod
    def age(self):
        pass

    @abstractmethod
    def avaliacaoEstadoAtual(self, recompensa):
        pass

    def instala(self, sensor):
        self.sensores.append(sensor)

    def comunica(self, mensagem, de_agente):
        print(f"Agente {self.id} recebeu de {de_agente.id}: {mensagem}")

    def set_estado_agente(self, estado):
        self.ativo = estado

    def perceber(self):
        leituras = []
        for sensor in self.sensores:
            leituras.append(sensor.ler(self.ambiente, self))
        return leituras