from src.problemas.farol.ambiente_farol import AmbienteFarol
from src.agentes.agente_evolutivo import AgenteEvolutivo
from src.problemas.farol.sensor_proximidade import SensorProximidade
from src.problemas.farol.sensor_luminosidade import SensorLuminosidade
# A classe Observacao já é retornada pelo ambiente, não precisamos de instanciar diretamente aqui,
# mas se precisares para type hinting:
from src.core.defs import Observacao


# Mock da rede neuronal (para o agente não crashar ao inicializar)
class MockRede:
    def __init__(self, n_inputs):
        self.num_inputs = n_inputs

    def forward(self, inputs):
        return [0, 0]  # Retorna sempre paragem (não interessa para este teste)


def imprimir_leitura(cenario, agente, esperado_luz="?"):
    """
    Função auxiliar para formatar o output do teste.
    """
    # 1. Forçar o ambiente a calcular a observação para este agente na posição atual
    obs = agente.ambiente.observacaoPara(agente)

    # Os dados vêm numa lista: [Luz, Prox_N, Prox_S, Prox_E, Prox_O]
    dados = obs.dados

    print(f"\n--- Cenário: {cenario} ---")
    print(f"Posição Agente: {agente.posicao}")
    print(f"Posição Farol:  {agente.ambiente.pos_farol}")
    print(f"Leituras Brutas: {dados}")

    # Interpretação (Assumindo a ordem de instalação abaixo: Luz, N, S, E, O)
    luz = dados[0]
    prox_n = dados[1]
    prox_s = dados[2]
    prox_e = dados[3]
    prox_o = dados[4]

    print(f"  > Luz:          {luz:.4f}  [Esperado: {esperado_luz}]")
    print(f"  > Parede Norte: {prox_n:.4f}")
    print(f"  > Parede Sul:   {prox_s:.4f}")
    print(f"  > Parede Este:  {prox_e:.4f}")
    print(f"  > Parede Oeste: {prox_o:.4f}")


if __name__ == "__main__":
    print(">>> A INICIAR TESTE UNITÁRIO DE SENSORES <<<")

    # 1. Setup do Ambiente
    # Cria uma grelha 10x10. Farol em (9,9).
    # O teu código do AmbienteFarol já adiciona obstáculos fixos (ex: em 5,5).
    env = AmbienteFarol(10, 10)
    env.inicia_ambiente()  # ou inicia_ambiente(), conforme o nome que deixaste

    # 2. Setup do Agente
    # Criamos um agente com uma rede "falsa" que aceita 5 inputs
    agente = AgenteEvolutivo(id_agente=1, ambiente=env, genoma=None, rede_neuronal=MockRede(5))

    # 3. Instalação dos Sensores (A ORDEM É IMPORTANTE)
    # Índice 0
    agente.instala(SensorLuminosidade())
    # Índices 1, 2, 3, 4
    agente.instala(SensorProximidade(0, -1))  # Norte
    agente.instala(SensorProximidade(0, 1))  # Sul
    agente.instala(SensorProximidade(1, 0))  # Este
    agente.instala(SensorProximidade(-1, 0))  # Oeste

    env.adiciona_agente(agente)

    # --- EXECUÇÃO DOS CASOS DE TESTE ---

    # CASO 1: Perto do Farol (Sem obstáculos)
    # Farol=(9,9). Agente=(8,9). Distância=1.
    agente.posicao = (8, 9)
    # Atualiza a posição no ambiente também (para garantir consistência)
    env.pos_agente = (8, 9)
    imprimir_leitura("Perto do Farol (1 casa de distância)", agente, esperado_luz="Alto (~0.9)")

    # CASO 2: Longe do Farol
    # Agente no início (0,0).
    agente.posicao = (0, 0)
    env.pos_agente = (0, 0)
    imprimir_leitura("Longe do Farol (Canto oposto)", agente, esperado_luz="Baixo (< 0.2)")

    # CASO 3: Colado a uma Parede a Norte
    # O teu ambiente cria obstáculos em (5,5), (6,5), etc.
    # Vamos colocar o agente em (5,6) -> Olhar para Norte vê a parede em (5,5).
    agente.posicao = (5, 6)
    env.pos_agente = (5, 6)
    imprimir_leitura("Colado a Obstáculo a Norte", agente, esperado_luz="Depende")
    # O sensor Norte (índice 1) deve dar 1.0 (Muito perto)

    # CASO 4: Na Sombra (Atrás de um obstáculo)
    # Obstáculo em (5,5). Farol em (9,9).
    # Se o agente estiver em (2,2), a linha de visão passa perto de (5,5)?
    # Vamos testar algo mais direto: Agente (4,4) -> Parede (5,5) -> Farol (9,9)
    # Nota: Numa grelha discreta o RayCasting por vezes "passa ao lado" pelos cantos.
    # Testa posições alinhadas se possível.
    agente.posicao = (4, 4)
    env.pos_agente = (4, 4)
    imprimir_leitura("Teste de Sombra (Atrás de obstáculo)", agente, esperado_luz="ZERO (ou muito baixo)")