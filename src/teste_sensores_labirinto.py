# --- 3. Script de Teste (Main) ---
from src.agentes.agente_rl import AgenteRL
from src.core.agente import Agente
from src.problemas.labirinto.ambiente_labirinto import AmbienteLabirinto
from src.problemas.labirinto.sensor_visao import SensorVisao


def imprimir_estado(agente, leituras):
    """Função auxiliar para mostrar os dados bonitos no terminal"""
    print(f"-> Posição do Agente: {agente.posicao}")
    print(f"   Leituras [Norte, Sul, Este, Oeste]: {leituras}")
    # Nota: A ordem depende de como instalamos os sensores no main
    print("-" * 40)


def main():
    print("=== INICIANDO TESTE DE SENSORES DE VISÃO ===\n")

    # 1. Setup
    labirinto = AmbienteLabirinto()
    robo = AgenteRL(1, labirinto)

    # 2. Instalar Sensores (Norte, Sul, Este, Oeste)
    # Norte (0, -1), Sul (0, 1), Este (1, 0), Oeste (-1, 0)
    robo.instala(SensorVisao(0, -1))  # Índice 0
    robo.instala(SensorVisao(0, 1))  # Índice 1
    robo.instala(SensorVisao(1, 0))  # Índice 2
    robo.instala(SensorVisao(-1, 0))  # Índice 3

    print("Sensores Instalados: Norte, Sul, Este, Oeste")
    print("-" * 40)

    # --- CENÁRIO 1: Canto Superior Esquerdo (Espaço Livre) ---
    # Esperado: Paredes longe a Sul e Este, Paredes encostadas a Norte e Oeste (limites)
    robo.posicao = (0, 0)
    leituras = labirinto.observacaoPara(robo).__getattribute__("dados")
    print("CENÁRIO 1: Canto (0,0)")
    imprimir_estado(robo, leituras)
    # Esperado aprox: [1, 9, 4, 1] (Norte bate logo na borda, Este bate na parede x=5)

    # --- CENÁRIO 2: Encostado à Parede Vertical (Lado Esquerdo) ---
    # A parede está em x=5. O Robô está em x=4.
    robo.posicao = (4, 4)
    leituras = labirinto.observacaoPara(robo).__getattribute__("dados")
    print("CENÁRIO 2: De cara para a parede (4,4)")
    imprimir_estado(robo, leituras)
    # O sensor ESTE (índice 2) deve dar 1 (a parede está logo ali)

    # --- CENÁRIO 3: O Buraco na Parede ---
    # A parede está em x=5, mas em y=5 há um buraco.
    robo.posicao = (4, 5)
    leituras = labirinto.observacaoPara(robo).__getattribute__("dados")
    print("CENÁRIO 3: Olhando pelo buraco (4,5)")
    imprimir_estado(robo, leituras)
    # O sensor ESTE (índice 2) deve ver LONGE (atravessar o buraco até o fim do mapa)

    # --- CENÁRIO 4: Perto da Parede Horizontal (y=2) ---
    # Parede em y=2, x=6..9. Robo em (7, 3) (abaixo da parede)
    robo.posicao = (7, 3)
    leituras = labirinto.observacaoPara(robo).__getattribute__("dados")
    print("CENÁRIO 4: Abaixo da parede horizontal (7,3)")
    imprimir_estado(robo, leituras)
    # O sensor NORTE (índice 0) deve dar 1 (bate na parede em y=2)


if __name__ == "__main__":
    main()