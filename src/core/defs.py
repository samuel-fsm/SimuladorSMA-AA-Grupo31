# src/defs.py
from enum import Enum

class TipoAccao(Enum):
    MOVER = 1
    ESPERAR = 4

class Accao:
    def __init__(self, tipo, parametros=None):
        self.tipo = tipo
        self.parametros = parametros if parametros else {}

    def __repr__(self):
        return f"Accao({self.tipo},Params={self.parametros})"

class Observacao:
    def __init__(self, dados):
        self.dados = dados