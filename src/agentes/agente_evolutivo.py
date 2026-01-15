from src.core.agente import Agente
from src.core.defs import TipoAccao, Accao


class AgenteEvolutivo(Agente):
    ACTIONS = {
        "N": (0, -1),
        "S": (0, 1),
        "E": (1, 0),
        "O": (-1, 0),
    }
    def __init__(self, id_agente, ambiente, genoma, rede_neuronal):
        super().__init__(id_agente, ambiente)
        self.genoma = genoma
        self.rede_neuronal = rede_neuronal

        self.fitness = 0.0
        self.fitness_final = 0.0
        self.num_passos = 0
        self.recompensa_novidade = None

    def age(self):
        if self.ultima_observacao is None:
            return Accao(TipoAccao.ESPERAR)

        inputs = self.ultima_observacao.dados

        if(len(inputs) != self.rede_neuronal.num_inputs):
            return Accao(TipoAccao.ESPERAR)

        outputs = self.rede_neuronal.forward(inputs)

        ordem = ["N", "S", "E", "O"]

        melhor_idx = outputs.index(max(outputs))

        accao_key = ordem[melhor_idx]
        dx, dy = self.ACTIONS[accao_key]

        return Accao(TipoAccao.MOVER, {"dx": dx, "dy": dy})

    def avaliacaoEstadoAtual(self, recompensa):
        self.fitness += recompensa
        if self.ultima_observacao:
            self.recompensa_novidade = self.posicao

    def obter_dados_fitness(self):
        return {
            'objetivo': self.fitness,
            'recompensa_novidade': self.recompensa_novidade,
            'genoma': self.genoma
        }

