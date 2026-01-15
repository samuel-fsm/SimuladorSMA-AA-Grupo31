
from src.core.simulacao import MotorDeSimulacao
from src.problemas.farol.ambiente_farol import AmbienteFarol
from src.problemas.farol.sensor_luminosidade import SensorLuminosidade
from src.problemas.farol.sensor_proximidade import SensorProximidade
from src.problemas.labirinto.ambiente_labirinto import AmbienteLabirinto
from src.agentes.agente_rl import AgenteRL
from src.agentes.agente_evolutivo import AgenteEvolutivo
from src.evolucao.algoritmo_genetico import AlgoritmoGenetico
from src.agentes.rede_neuronal import RedeNeuronal
from src.problemas.labirinto.sensor_visao import SensorVisao
from src.utils.interface_grafica import InterfaceGrafica
from src.utils.operacoes import Operacoes  # Necessário para guardar/carregar RL
import matplotlib.pyplot as plt
import numpy as np

# --- CONFIGURAÇÕES GERAIS ---
TIPO_AMBIENTE = "FAROL"  # "FAROL" ou "LABIRINTO"
USAR_GUI = True
DELAY_VISUAL = 0.05

# --- CONFIGURAÇÕES EVOLUTIVAS ---
POP_SIZE = 50
GERACOES = 100
MAX_PASSOS = 150
MUTATION_RATE = 0.05
HIDDEN_LAYERS = 10

def criar_ambiente():
    if TIPO_AMBIENTE == "FAROL":
        return AmbienteFarol(10, 10)
    else:
        return AmbienteLabirinto(10, 10)


def configurar_sensores(agente, env):
    if isinstance(env, AmbienteFarol):
        agente.instala(SensorProximidade(0, -1))  # N
        agente.instala(SensorProximidade(0, 1))  # S
        agente.instala(SensorProximidade(-1, 0))  # O
        agente.instala(SensorProximidade(1, 0))  # E
        agente.instala(SensorLuminosidade())  # Luz
        return 5
    elif isinstance(env, AmbienteLabirinto):
        agente.instala(SensorVisao(0, -1))
        agente.instala(SensorVisao(0, 1))
        agente.instala(SensorVisao(1, 0))
        agente.instala(SensorVisao(-1, 0))
        return 4
    return 0


def gerar_grafico_aprendizagem(dados, titulo, label_x, label_y, nome_ficheiro):
    plt.figure(figsize=(10, 6))
    plt.plot(dados, label='Dados Brutos', alpha=0.3)

    window_size = 20
    if len(dados) >= window_size:
        media_movel = np.convolve(dados, np.ones(window_size) / window_size, mode='valid')
        plt.plot(range(window_size - 1, len(dados)), media_movel, color='red', label=f'Média Móvel ({window_size} ep.)')

    plt.title(titulo)
    plt.xlabel(label_x)
    plt.ylabel(label_y)
    plt.legend()
    plt.grid(True)
    plt.savefig(nome_ficheiro)
    plt.close()
    print(f"Gráfico guardado: {nome_ficheiro}")


def testar_rl():
    print(f"\n>>> A Iniciar Q-Learning (RL) em {TIPO_AMBIENTE} <<<")
    ops = Operacoes()
    nome_ficheiro = f"cerebro_rl_{TIPO_AMBIENTE.lower()}.json"
    env = criar_ambiente()

    if TIPO_AMBIENTE == "FAROL":
        num_episodios = 5000
        decay_episodio = 0.99
        partilhar_cerebro = False
    else:  # LABIRINTO
        num_episodios = 5000
        decay_episodio = 0.999
        partilhar_cerebro = True

    agentes_ativos = []

    agente1 = AgenteRL(1, env, tipo_ambiente=TIPO_AMBIENTE, epsilon=1.0, epsilon_min=0.01, epsilon_decay=1.0)

    if TIPO_AMBIENTE == "LABIRINTO":
        agente1.posicao = (0, 0)
        agente2 = AgenteRL(2, env, tipo_ambiente=TIPO_AMBIENTE, epsilon=1.0, epsilon_min=0.01, epsilon_decay=1.0)
        agente2.posicao = (0, 9)
        agentes_ativos = [agente1, agente2]
    else:
        agente1.posicao = (0, 0)
        agentes_ativos = [agente1]

    existe = ops.carrega_qtable_agente_rl(agente1, nome_ficheiro)

    if len(agentes_ativos) > 1 and partilhar_cerebro:
        agentes_ativos[1].q_table = agentes_ativos[0].q_table
        print(" > Modo Cooperativo: Cérebro Partilhado ativado.")

    if not existe: print(" > A começar treino do zero.")

    for ag in agentes_ativos: configurar_sensores(ag, env)

    historico_recompensas = []
    historico_passos = []
    historico_sucesso = []
    historico_dif_passos = []
    viz = InterfaceGrafica(env) if USAR_GUI else None

    for episodio in range(1, num_episodios + 1):
        env.inicia_ambiente()
        env.agentes = []

        for ag in agentes_ativos:
            if TIPO_AMBIENTE == "LABIRINTO":
                ag.posicao = (0, 0) if ag.id == 1 else (0, 9)
            else:
                ag.posicao = (0, 0)

            ag.recompensa_acumulada = 0.0
            ag.ultima_observacao = None
            env.adiciona_agente(ag)
            ag.ultima_observacao = env.observacaoPara(ag)

        for ag in agentes_ativos:
            if ag.epsilon > ag.epsilon_min:
                ag.epsilon *= decay_episodio

        mostrar = USAR_GUI and (episodio > num_episodios - 5)
        motor = MotorDeSimulacao(env, max_passos=MAX_PASSOS, delay=(DELAY_VISUAL if mostrar else 0))
        motor.executa(visualizador=(viz if mostrar else None))

        recompensa_episodio = sum([a.recompensa_acumulada for a in agentes_ativos]) / len(agentes_ativos)
        historico_recompensas.append(recompensa_episodio)
        historico_passos.append(motor.passo_atual)
        chegadas = sum([1 for a in agentes_ativos if a.posicao == (9, 9) or a.posicao == (-1000, -1000)])
        historico_sucesso.append(1 if chegadas == len(agentes_ativos) else 0)

        if len(agentes_ativos) == 2:
            dist1 = 0 if agentes_ativos[0].posicao == (-1000, -1000) else abs(agentes_ativos[0].posicao[0] - 9) + abs(
                agentes_ativos[0].posicao[1] - 9)
            dist2 = 0 if agentes_ativos[1].posicao == (-1000, -1000) else abs(agentes_ativos[1].posicao[0] - 9) + abs(
                agentes_ativos[1].posicao[1] - 9)
            historico_dif_passos.append(abs(dist1 - dist2))
        else:
            historico_dif_passos.append(0)

        if episodio % 50 == 0:
            print(
                f"Episódio {episodio}: Recompensa = {recompensa_episodio:.2f} | Passos = {motor.passo_atual} | Epsilon = {agentes_ativos[0].epsilon:.4f}")

    ops.armazena_qtable_agente_rl(agentes_ativos[0], nome_ficheiro)
    gerar_grafico_aprendizagem(historico_recompensas, f"Recompensa RL ({TIPO_AMBIENTE})", "Ep", "R",
                               f"grafico_rl_reward_{TIPO_AMBIENTE}.png")
    gerar_grafico_aprendizagem(historico_passos, f"Passos RL ({TIPO_AMBIENTE})", "Ep", "Passos",
                               f"grafico_rl_steps_{TIPO_AMBIENTE}.png")
    gerar_grafico_aprendizagem(historico_sucesso, f"Taxa de Sucesso RL ({TIPO_AMBIENTE})",
                               "Ep", "Sucesso", f"grafico_rl_sucesso_{TIPO_AMBIENTE}.png")

    if TIPO_AMBIENTE == "LABIRINTO":
        gerar_grafico_aprendizagem(historico_dif_passos, "Coordenação (Diferença de Distância)",
                                   "Ep", "Delta", f"grafico_rl_diff_{TIPO_AMBIENTE}.png")


def testar_evolutivo_manual():
    print(f"\n>>> A Iniciar Neuroevolução (Novelty Search) em {TIPO_AMBIENTE} <<<")

    algo = AlgoritmoGenetico(
        tamanho_populacao=POP_SIZE,
        taxa_mutacao=MUTATION_RATE,
        num_hidden=HIDDEN_LAYERS,
        max_passos=MAX_PASSOS,
        tipo_ambiente=TIPO_AMBIENTE
    )

    algo.criar_populacao_inicial()
    historico_fitness = []
    historico_novidade = []
    historico_sucesso = []
    historico_passos = []

    for g in range(GERACOES):
        melhor_fit_jogo, passos_melhor = algo.avaliar_populacao()

        historico_fitness.append(melhor_fit_jogo)
        historico_novidade.append(len(algo.arquivo_novidade))
        historico_sucesso.append(1 if melhor_fit_jogo >= 90 else 0)
        historico_passos.append(passos_melhor)

        tamanho_arquivo = len(algo.arquivo_novidade)
        print(
            f"Geração {g + 1}/{GERACOES} | Fit: {melhor_fit_jogo:.2f} | Passos: {passos_melhor} | Novidade: {tamanho_arquivo}")

        if USAR_GUI and (g == GERACOES - 1):
            pass

        algo.proxima_geracao()

    print("\n>>> A guardar resultados finais... <<<")

    nome_grafico = f"grafico_evo_fitness_{TIPO_AMBIENTE}.png"
    gerar_grafico_aprendizagem(historico_fitness, f"Evolução Fitness Genético ({TIPO_AMBIENTE})", "Gerações",
                               "Melhor Fitness", nome_grafico)
    if TIPO_AMBIENTE == "FAROL":
        gerar_grafico_aprendizagem(historico_novidade, "Evolução da Novidade",
                                   "Gerações", "Tamanho Arquivo", f"grafico_evo_novidade_{TIPO_AMBIENTE}.png")

    gerar_grafico_aprendizagem(historico_sucesso, "Taxa de Sucesso (Estimada)",
                               "Gerações", "Sucesso", f"grafico_evo_sucesso_{TIPO_AMBIENTE}.png")
    gerar_grafico_aprendizagem(historico_passos, f"Passos do Melhor Agente ({TIPO_AMBIENTE})",
                               "Gerações", "Passos", f"grafico_evo_steps_{TIPO_AMBIENTE}.png")

    if algo.melhor_genoma_global:
        nome_json = f"melhor_genoma_{TIPO_AMBIENTE}.json"
        ops = Operacoes()
        arquitetura = [algo.n_inputs, algo.n_hidden, algo.n_outputs]
        ops.armazena_top_genoma(algo.melhor_genoma_global, arquitetura, nome_json)
    else:
        print("Erro: Nenhum genoma válido encontrado.")


def executar_modo_teste_rl():
    print(f"\n>>> A Iniciar MODO DE TESTE (Avaliação RL) em {TIPO_AMBIENTE} <<<")

    ops = Operacoes()
    nome_ficheiro = f"cerebro_rl_{TIPO_AMBIENTE.lower()}.json"
    env = criar_ambiente()

    agentes_ativos = []

    if TIPO_AMBIENTE == "LABIRINTO":
        agente1 = AgenteRL(1, env, tipo_ambiente=TIPO_AMBIENTE)
        agente2 = AgenteRL(2, env, tipo_ambiente=TIPO_AMBIENTE)

        if not ops.carrega_qtable_agente_rl(agente1, nome_ficheiro):
            print("ERRO: Não existe cérebro treinado. Corre o treino primeiro.")
            return

        agente2.q_table = agente1.q_table
        agentes_ativos = [agente1, agente2]

    else:
        agente1 = AgenteRL(1, env, tipo_ambiente=TIPO_AMBIENTE)

        if not ops.carrega_qtable_agente_rl(agente1, nome_ficheiro):
            print("ERRO: Não existe cérebro treinado.")
            return

        agentes_ativos = [agente1]

    for ag in agentes_ativos:
        configurar_sensores(ag, env)
        ag.modo_teste()

    viz = InterfaceGrafica(env) if USAR_GUI else None

    total_episodios = 10
    sucessos = 0
    passos_totais = 0

    for ep in range(total_episodios):
        env.inicia_ambiente()
        env.agentes = []

        for ag in agentes_ativos:
            if TIPO_AMBIENTE == "LABIRINTO":
                ag.posicao = (0, 0) if ag.id == 1 else (0, 9)
            else:
                ag.posicao = (0, 0)

            ag.ultima_observacao = None
            env.adiciona_agente(ag)
            ag.ultima_observacao = env.observacaoPara(ag)

        motor = MotorDeSimulacao(env, max_passos=MAX_PASSOS, delay=DELAY_VISUAL)
        motor.executa(visualizador=viz)

        chegadas = 0
        info = []

        for ag in agentes_ativos:
            if ag.posicao == (9, 9) or ag.posicao == (-1000, -1000):
                chegadas += 1
                info.append(f"A{ag.id}: SUCESSO")
            else:
                info.append(f"A{ag.id}: FALHOU")

        passos_totais += motor.passo_atual

        if chegadas == len(agentes_ativos):
            sucessos += 1
            print(f"Teste {ep + 1}: SUCESSO TOTAL ({motor.passo_atual} passos). {info}")
        else:
            print(f"Teste {ep + 1}: INCOMPLETO/FALHA. {info}")

    print("\n" + "=" * 30)
    print(f"RESULTADOS FINAIS (RL - {TIPO_AMBIENTE})")
    print(f"Taxa de Sucesso: {(sucessos / total_episodios) * 100}%")
    print(f"Média de Passos: {passos_totais / total_episodios}")
    print("=" * 30 + "\n")


def executar_modo_teste_evolutivo():
    print(f"\n>>> A Iniciar MODO DE TESTE (Neuroevolução) em {TIPO_AMBIENTE} <<<")

    ops = Operacoes()
    nome_ficheiro = f"melhor_genoma_{TIPO_AMBIENTE}.json"

    genes, arquitetura = ops.carrega_top_genoma(nome_ficheiro)
    if genes is None:
        print("ERRO: Não existe genoma treinado. Corre a evolução (Opção 3) primeiro.")
        return

    rede_treinada = RedeNeuronal(genes, arquitetura[0], arquitetura[1], arquitetura[2])

    env = criar_ambiente()
    viz = InterfaceGrafica(env) if USAR_GUI else None

    total_episodios = 10
    sucessos_totais = 0
    passos_acumulados = 0

    for ep in range(total_episodios):
        env.inicia_ambiente()
        env.agentes = []
        equipa = []

        if TIPO_AMBIENTE == "LABIRINTO":
            agente1 = AgenteEvolutivo(1, env, genes, rede_treinada)
            agente1.posicao = (0, 0)

            agente2 = AgenteEvolutivo(2, env, genes, rede_treinada)
            agente2.posicao = (0, 9)

            equipa = [agente1, agente2]
        else:
            agente1 = AgenteEvolutivo(1, env, genes, rede_treinada)
            agente1.posicao = (0, 0)
            equipa = [agente1]

        for ag in equipa:
            configurar_sensores(ag, env)
            env.adiciona_agente(ag)
            ag.ultima_observacao = env.observacaoPara(ag)

        motor = MotorDeSimulacao(env, max_passos=MAX_PASSOS, delay=DELAY_VISUAL)
        motor.executa(visualizador=viz)

        chegadas = 0
        info = []
        for ag in equipa:
            if ag.posicao == (9, 9) or ag.posicao == (-1000, -1000):
                chegadas += 1
                info.append(f"A{ag.id}: SUCESSO")
            else:
                info.append(f"A{ag.id}: FALHOU")

        passos_acumulados += motor.passo_atual

        if chegadas == len(equipa):
            sucessos_totais += 1
            print(f"Teste {ep + 1}: SUCESSO TOTAL ({motor.passo_atual} passos). {info}")
        else:
            print(f"Teste {ep + 1}: INCOMPLETO/FALHA. {info}")

    taxa_sucesso = (sucessos_totais / total_episodios) * 100
    media_passos = passos_acumulados / total_episodios

    print("\n" + "=" * 30)
    print(f"RESULTADOS FINAIS (Evolutivo - {TIPO_AMBIENTE})")
    print(f"Taxa de Sucesso: {taxa_sucesso}%")
    print(f"Média de Passos: {media_passos}")
    print("=" * 30 + "\n")


if __name__ == "__main__":
    print("Escolha a operação:")
    print("1. Treinar Agente RL")
    print("2. Testar Agente RL (Modo Avaliação)")
    print("3. Evoluir Agentes (Genético - Treino)")
    print("4. Testar Melhor Genoma (Modo Avaliação)")

    opcao = input("Opção: ")

    if opcao == "1":
        MODO_AGENTE = "RL"
        testar_rl()
    elif opcao == "2":
        MODO_AGENTE = "RL"
        executar_modo_teste_rl()
    elif opcao == "3":
        MODO_AGENTE = "EVOLUTIVO"
        testar_evolutivo_manual()
    elif opcao == "4":
        MODO_AGENTE = "EVOLUTIVO"
        executar_modo_teste_evolutivo()
    else:
        print("Opção inválida.")