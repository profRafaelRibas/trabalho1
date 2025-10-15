from maspy import *
from random import randint
from utils import log_agente, calcular_distancia, consumo_bateria




class RoboEntregador(Agent):
    """Robô autônomo que participa de negociações e executa entregas."""

    def __init__(self, nome, ambiente, monitor=None):
        super().__init__(nome)
        self.env = ambiente
        self.monitor = monitor
        self.posicao = (randint(0, 4), randint(0, 4))
        self.bateria = randint(60, 100)
        self.ocupado = False
        log_agente(self.my_name, f"Iniciado em {self.posicao} (bateria={self.bateria}%)", cor="azul")

    # ==========================================================
    # CÁLCULO DE CUSTO
    # ==========================================================
    def calcular_custo(self, tarefa):
        """Calcula custo considerando distância até origem e nível de bateria."""
        d = calcular_distancia(self.posicao, tarefa["origem"])
        custo = d * 0.5 + (100 - self.bateria) * 0.3
        if self.ocupado:
            custo += 10
        return round(custo, 2)

    # ==========================================================
    # RECEBER PEDIDO DE PROPOSTA (mensagem externa)
    # ==========================================================
    @pl(gain, Goal("pedido_proposta", Any))
    def receber_pedido_proposta(self, src, tarefa):
        """Responde com uma proposta de custo ao gestor."""
        custo = self.calcular_custo(tarefa)
        proposta = {"tarefa_id": tarefa["id"], "robo": self.my_name, "custo": custo}
        log_agente(self.my_name, f"💬 Pedido p/ tarefa {tarefa['id']} → proposta enviada (custo={custo})", cor="branco")
        self.monitor.propostas_enviadas += 1  # se o monitor for acessível
        self.send("Gestor", tell, Belief("proposta", proposta))

    # ==========================================================
    # EXECUTAR TAREFA (após aceite)
    # ==========================================================
    @pl(gain, Belief("tarefa_aceita", Any))
    def executar_tarefa(self, src, tarefa):
        """Executa a entrega quando recebe aceite do Gestor."""
        id_tarefa, origem, destino = tarefa["id"], tarefa["origem"], tarefa["destino"]
        self.ocupado = True
        log_agente(self.my_name, f"🚚 Executando entrega {id_tarefa}", cor="verde")

        # --- deslocamento até origem ---
        gasto1 = consumo_bateria(calcular_distancia(self.posicao, origem))
        self.bateria = max(0, self.bateria - gasto1)
        if self.bateria <= 0:
            log_agente(self.my_name, "⚠️ Bateria esgotada! Interrompendo tarefa.", cor="vermelho")
            return
        self.posicao = origem
        self.wait(1)
        self.env.coletar_pacote(self.my_name, id_tarefa)

        # --- deslocamento até destino ---
        gasto2 = consumo_bateria(calcular_distancia(origem, destino))
        self.bateria = max(0, self.bateria - gasto2)
        if self.bateria <= 0:
            log_agente(self.my_name, "⚠️ Bateria esgotada antes da entrega!", cor="vermelho")
            return
        self.posicao = destino
        self.wait(1)
        self.env.entregar_pacote(self.my_name, id_tarefa)

        # --- finalização ---
        self.ocupado = False
        if self.monitor:
            self.monitor.registrar_energia(self.bateria)

        log_agente(self.my_name, f"✅ Tarefa {id_tarefa} concluída. Bateria={self.bateria}%", cor="azul")
        self.send("Gestor", tell, Belief("tarefa_concluida", id_tarefa))

    # ==========================================================
    # PROPOSTA RECUSADA
    # ==========================================================
    @pl(gain, Belief("proposta_recusada", Any))
    def proposta_recusada(self, src, tarefa_id):
        """Feedback caso a proposta do robô não seja escolhida."""
        log_agente(self.my_name, f"Proposta recusada para tarefa {tarefa_id}", cor="vermelho")
