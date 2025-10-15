from maspy import *
from ambiente import Armazem
from robo import RoboEntregador
from gestor import GestorTarefas
from utils import log_agente, Monitoramento
from time import time, sleep

monitor = Monitoramento()
monitor.inicio_execucao = time()  # marca início da simulação

def main():
    print("\n🚀 INICIANDO SIMULAÇÃO DO ARMAZÉM AUTÔNOMO 🚀\n")

    armazem = Armazem("Armazem")
    monitor = Monitoramento()
    monitor.registrar_total(len(armazem.pacotes))
    robos = [RoboEntregador(f"Robo{i}", armazem, monitor) for i in range(1, 6)]
    gestor = GestorTarefas("Gestor", armazem, robos, monitor)

    admin = Admin()
    # Conecta todos os agentes ao ambiente
    admin.connect_to([gestor] + robos, [armazem])
   
    gestor.add(Goal("gerenciar_tarefas"))

    sleep(0.5)

    Admin().start_system()

if __name__ == "__main__":
    main()
