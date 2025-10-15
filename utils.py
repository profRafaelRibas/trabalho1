import math
from colorama import Fore, Style

def calcular_distancia(p1, p2):
    return round(math.dist(p1, p2), 2)

def consumo_bateria(distancia, fator_consumo=0.8):
    return int(distancia * fator_consumo)

def log_agente(nome, msg, cor="azul"):
    cores = {
        "azul": Fore.CYAN, "verde": Fore.GREEN, "amarelo": Fore.YELLOW,
        "vermelho": Fore.RED, "roxo": Fore.MAGENTA, "branco": Fore.WHITE
    }
    cor_final = cores.get(cor, Fore.WHITE)
    print(f"{cor_final}[{nome}] {msg}{Style.RESET_ALL}")

class Monitoramento:
    def __init__(self):
        self.tarefas_total = 0
        self.tarefas_concluidas = 0
        self.custos = []
        self.energia_final = []
        self.propostas_enviadas = 0       # 🆕 contador de propostas
        self.inicio_execucao = None       # 🆕 tempo inicial
        self.fim_execucao = None          # 🆕 tempo final

    def registrar_tarefa(self, custo=None):
        self.tarefas_concluidas += 1
        if custo is not None:
            self.custos.append(custo)

    def registrar_total(self, total):
        self.tarefas_total = total

    def registrar_energia(self, bateria_restante):
        self.energia_final.append(bateria_restante)

    def resumo(self):
        print("\n📊 RELATÓRIO FINAL DO SISTEMA")
        print("-" * 40)
        print(f"Tarefas concluídas: {self.tarefas_concluidas}/{self.tarefas_total}")
        if self.custos:
            media = sum(self.custos) / len(self.custos)
            print(f"Custo médio de entrega: {media:.2f}")
        if self.energia_final:
            media_bat = sum(self.energia_final) / len(self.energia_final)
            print(f"Bateria média restante: {media_bat:.1f}%")
        print("-" * 40)
