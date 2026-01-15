import matplotlib.pyplot as plt  # Opcional: para gráficos, se não tiveres remove
from src.problemas.labirinto.ambiente_labirinto import AmbienteLabirinto
from src.agentes.agente_rl import AgenteRL
from src.problemas.labirinto.sensor_visao import SensorVisao


def testar_aprendizagem():
    print("--- INICIANDO TREINO DO AGENTE RL ---")

    # 1. Configuração Inicial
    labirinto = AmbienteLabirinto()  # Porta em (9,9)
    agente = AgenteRL(1, labirinto, alpha=0.1, gamma=0.9, epsilon=1.0)  # Epsilon 1.0 = 100% aleatório no início

    # Instalar Sensores (Indispensável!)
    agente.instala(SensorVisao(0, -1))  # Norte
    agente.instala(SensorVisao(0, 1))  # Sul
    agente.instala(SensorVisao(1, 0))  # Este
    agente.instala(SensorVisao(-1, 0))  # Oeste

    # Histórico para análise
    historico_recompensas = []
    historico_passos = []

    # 2. Loop de Episódios (Treino)
    NUM_EPISODIOS = 200

    for episodio in range(NUM_EPISODIOS):
        # Reset do Ambiente e Agente para cada nova tentativa
        agente.posicao = (0, 0)  # Volta ao início
        agente.recompensa_acumulada = 0
        agente.estado_anterior = None
        agente.ultima_accao_key = None

        # Gera a primeira observação antes de começar
        agente.ultima_observacao = labirinto.observacaoPara(agente)

        passos = 0
        terminou = False

        while not terminou and passos < 100:  # Limite de 100 passos para não ficar preso
            # A. Agente Decide
            acao = agente.age()

            # B. Ambiente Reage
            recompensa, terminou = labirinto.agir(acao, agente)

            # C. Agente Aprende (CRÍTICO!)
            agente.avaliacaoEstadoAtual(recompensa)

            passos += 1

            # Atualizar observação para o próximo ciclo (importante para o método age funcionar)
            agente.ultima_observacao = labirinto.observacaoPara(agente)

        # Guardar estatísticas
        historico_recompensas.append(agente.recompensa_acumulada)
        historico_passos.append(passos)

        # Log a cada 20 episódios
        if (episodio + 1) % 20 == 0:
            print(
                f"Episódio {episodio + 1}: Passos={passos} | Recompensa={agente.recompensa_acumulada:.2f} | Epsilon={agente.epsilon:.4f}")

    print("\n--- TREINO TERMINADO ---")

    # 3. Verificação da Q-Table (O "Cérebro")
    # Vamos ver se ele aprendeu que bater na parede é mau
    print("\nExemplo de Memória (Q-Table):")
    # Estado (0,0,0,0) seria cercado de paredes (impossível no inicio),
    # mas (2,2,2,2) é espaço aberto.

    count_aprendido = 0
    for estado, accoes in agente.q_table.items():
        # Se houver valores diferentes de 0.0, ele aprendeu algo!
        if any(v != 0.0 for v in accoes.values()):
            count_aprendido += 1
            if count_aprendido <= 5:  # Mostra só os primeiros 5 estados aprendidos
                print(f"Estado {estado}: {accoes}")

    print(f"\nTotal de estados visitados e aprendidos: {len(agente.q_table)}")


if __name__ == "__main__":
    testar_aprendizagem()