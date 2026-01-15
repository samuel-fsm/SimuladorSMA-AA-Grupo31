from abc import ABC, abstractmethod

class Ambiente(ABC):

    def __init__(self, comprimento_ambiente, largura_ambiente):
        self.agentes = []
        self.comprimento_ambiente = comprimento_ambiente
        self.largura_ambiente = largura_ambiente
        #self.cadeado = threading.Lock()

    @abstractmethod
    def observacaoPara(self, agente):
        pass

    @abstractmethod
    def agir(self, accao, agente):
        pass

    @abstractmethod
    def atualizacao(self):
        pass

    def adiciona_agente(self, agente):
        self.agentes.append(agente)

    def get_agentes(self):
        return self.agentes

    @abstractmethod
    def inicia_ambiente(self):
        pass