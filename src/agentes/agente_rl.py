import random
from src.core.agente import Agente
from src.core.defs import Accao, TipoAccao


class AgenteRL(Agente):
    ACTIONS = {
        "N": (0, -1),
        "S": (0, 1),
        "E": (1, 0),
        "O": (-1, 0),
    }

    def __init__(self, id_agente, ambiente, tipo_ambiente="LABIRINTO", alpha=0.1, gamma=0.9, epsilon=1.0,
                 epsilon_min=0.01, epsilon_decay=1.0):
        super().__init__(id_agente, ambiente)
        self.tipo_ambiente = tipo_ambiente  # <--- NOVA FLEXIBILIDADE
        self.alpha = alpha
        self.gamma = gamma

        # Exploração
        self.epsilon = epsilon
        self.epsilon_min = epsilon_min
        self.epsilon_decay = epsilon_decay

        self.q_table = {}
        self.estado_anterior = None
        self.ultima_accao_key = None
        self.em_teste = False

    def converter_estado(self, obs):
        if obs is None: return None

        dados = getattr(obs, "dados", obs)

        if isinstance(dados, tuple):
            return dados

        if isinstance(dados, list):
            lista_estados = []
            for valor in dados:
                estado_sensor = self._discretizar(valor)
                lista_estados.append(estado_sensor)
            return tuple(lista_estados)

        return None

    def garantir_estado_na_Qtabela(self, estado):
        if estado not in self.q_table:
            self.q_table[estado] = {a: 0.0 for a in self.ACTIONS.keys()}

    def melhor_accao(self, estado):
        self.garantir_estado_na_Qtabela(estado)
        acoes = self.q_table[estado]
        max_Q = max(acoes.values())
        melhores_accoes = [a for a, q in acoes.items() if q == max_Q]
        return random.choice(melhores_accoes)

    def _accao_objeto(self, accao_key):
        dx, dy = self.ACTIONS[accao_key]
        return Accao(TipoAccao.MOVER, {"dx": dx, "dy": dy})

    def age(self):
        estado = self.converter_estado(self.ultima_observacao)

        if estado is None:
            accao_key = random.choice(list(self.ACTIONS.keys()))
            self.ultima_accao_key = accao_key
            self.ultima_accao = self._accao_objeto(accao_key)
            return self.ultima_accao

        self.garantir_estado_na_Qtabela(estado)
        self.estado_anterior = estado

        if random.random() < self.epsilon:
            accao_key = random.choice(list(self.ACTIONS.keys()))
        else:
            accao_key = self.melhor_accao(estado)

        self.ultima_accao_key = accao_key
        self.ultima_accao = self._accao_objeto(accao_key)
        return self.ultima_accao

    def avaliacaoEstadoAtual(self, recompensa):
        self.recompensa_acumulada += recompensa

        if self.em_teste: return  # Não aprende no teste

        if self.estado_anterior is None or self.ultima_accao_key is None: return

        obs_nova = self.ambiente.observacaoPara(self)
        estado_novo = self.converter_estado(obs_nova)
        if estado_novo is None: return

        self.garantir_estado_na_Qtabela(estado_novo)

        q_sa = self.q_table[self.estado_anterior][self.ultima_accao_key]
        max_q_prox = max(self.q_table[estado_novo].values())

        novo_Q = q_sa + self.alpha * (recompensa + self.gamma * max_q_prox - q_sa)
        self.q_table[self.estado_anterior][self.ultima_accao_key] = novo_Q

        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay

    def _discretizar(self, valor):
        """Discretização adaptativa baseada no ambiente."""
        if isinstance(valor, int): return valor

        if self.tipo_ambiente == "FAROL":
            if valor < 0.05:
                return 0  # Escuridao total
            elif valor < 0.5:
                return 1  # Luz fraca
            else:
                return 2  # Luz forte
        else:
            if valor < 0.3:
                return 0  # Longe
            elif valor < 0.7:
                return 1  # Perto
            else:
                return 2  # Muito Perto ou Colisao

    def modo_teste(self):
        self.epsilon = 0.0
        self.em_teste = True
        print(f"Agente RL {self.id}: Modo Teste (Congelado)")