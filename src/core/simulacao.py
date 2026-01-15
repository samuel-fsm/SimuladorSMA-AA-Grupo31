import time

class MotorDeSimulacao:
    def __init__(self, ambiente, max_passos=100, delay=0.5):
        self.ambiente = ambiente
        self.max_passos = max_passos
        self.delay = delay # isto obriga o programa a fazer uma pausa entre cada passa para ser mais fácil a visualização
        self.passo_atual = 0


    @staticmethod
    def cria(nome_do_ficheiro_parametros):
        pass

    def lista_agentes(self):
        return self.ambiente.get_agentes()

    def executa(self, visualizador=None):
        running = True

        agentes_concluidos = set()
        total_agentes = len(self.lista_agentes())

        while self.passo_atual < self.max_passos:
            if visualizador:
                running = visualizador.processar_eventos()
                if not running:
                    print("Janela fechada pelo utilizador.")
                    break
                visualizador.desenhar()

            self.ambiente.atualizacao()

            acoes_dos_agentes = {}

            for agente in self.lista_agentes():
                if agente.id in agentes_concluidos:
                    continue

                obs = self.ambiente.observacaoPara(agente)
                agente.observacao(obs)
                acao = agente.age()
                acoes_dos_agentes[agente] = acao

            for agente, acao in acoes_dos_agentes.items():
                recompensa, terminou = self.ambiente.agir(acao, agente)
                agente.avaliacaoEstadoAtual(recompensa)

                if terminou:
                    agentes_concluidos.add(agente.id)

            self.passo_atual += 1

            time.sleep(self.delay)

            if len(agentes_concluidos) == total_agentes:
                break