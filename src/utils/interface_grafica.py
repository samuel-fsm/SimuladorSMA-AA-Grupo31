import pygame
from src.core.defs import TipoAccao

class InterfaceGrafica:
    def __init__(self, ambiente, largura_ecra = 600, altura_ecra = 600):
        self.ambiente = ambiente
        self.largura_ecra = largura_ecra
        self.altura_ecra = altura_ecra

        self.tamanho_celula_x = self.largura_ecra // ambiente.comprimento_ambiente
        self.tamanho_celula_y = self.altura_ecra // ambiente.largura_ambiente

        self.COR_FUNDO = (30, 30, 30)  # Cinzento escuro
        self.COR_GRELHA = (50, 50, 50)
        self.COR_AGENTE = (0, 200, 255)  # Azul
        self.COR_FAROL = (255, 215, 0)  # Amarelo
        self.COR_PORTA = (255, 255, 255)
        self.COR_OBS = (200, 50, 50)  # Vermelho

        pygame.init()
        self.ecra = pygame.display.set_mode((largura_ecra, altura_ecra))
        pygame.display.set_caption('Simulador')
        self.clock = pygame.time.Clock()

    def processar_eventos(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
        return True

    def desenhar(self):
        self.ecra.fill(self.COR_FUNDO)

        for x in range(0, self.largura_ecra, self.tamanho_celula_x):
            pygame.draw.line(self.ecra, self.COR_GRELHA, (x, 0), (x, self.altura_ecra))
        for y in range(0, self.altura_ecra, self.tamanho_celula_y):
            pygame.draw.line(self.ecra, self.COR_GRELHA, (0, y), (self.largura_ecra, y))

        if hasattr(self.ambiente, 'pos_farol'):
            fx, fy = self.ambiente.pos_farol
            rect = (fx * self.tamanho_celula_x, fy * self.tamanho_celula_y, self.tamanho_celula_x, self.tamanho_celula_y)
            pygame.draw.rect(self.ecra, self.COR_FAROL, rect)

        if hasattr(self.ambiente, 'pos_porta'):
            px, py = self.ambiente.pos_porta
            rect = (px * self.tamanho_celula_x, py * self.tamanho_celula_y, self.tamanho_celula_x, self.tamanho_celula_y)
            pygame.draw.rect(self.ecra, self.COR_PORTA, rect)

        if hasattr(self.ambiente, 'obstaculos'):
            for obs in self.ambiente.obstaculos:
                ox, oy = obs.posicao
                rect = (ox * self.tamanho_celula_x, oy * self.tamanho_celula_y, self.tamanho_celula_x, self.tamanho_celula_y)
                pygame.draw.rect(self.ecra, self.COR_OBS, rect)
                pygame.draw.rect(self.ecra, (0, 0, 0), rect, 1)

        for agente in self.ambiente.agentes:
            if hasattr(agente, 'posicao'):
                ax, ay = agente.posicao

                centro_x = int(ax * self.tamanho_celula_x + self.tamanho_celula_x / 2)
                centro_y = int(ay * self.tamanho_celula_y + self.tamanho_celula_y / 2)
                raio = int(min(self.tamanho_celula_x, self.tamanho_celula_y) * 0.4)

                pygame.draw.circle(self.ecra, self.COR_AGENTE, (centro_x,centro_y), raio)

        pygame.display.flip()