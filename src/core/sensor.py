from abc import ABC, abstractmethod


class Sensor(ABC):
    def __init__(self, tipo):
        self.tipo = tipo

    @abstractmethod
    def ler(self, ambiente, agente):
        pass