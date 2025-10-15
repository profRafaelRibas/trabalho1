from maspy import *
from utils import log_agente, Monitoramento
from time import time

class GestorTarefas(Agent):
    """Coordena os robôs via Contract Net Protocol."""

    def __init__(self, nome, ambiente, robos, monitor=None):
        super().__init__(nome)
        self.env = ambiente
        self.robos = robos
        self.monitor = monitor or Monitoramento()
        self.propostas_recebidas = []
        self.tarefas_em_execucao = []
        self.simulacao_encerrada = False
        log_agente(self.my_name, f"Gestor iniciado com {len(robos)} robôs conectados.", cor="amarelo")               
        if self.monitor.inicio_execucao is None:
            self.monitor.inicio_execucao = time()


    # ==========================================================
    # CICLO PRINCIPAL
    # ==========================================================
    @pl(gain, Goal("gerenciar_tarefas"))
    def iniciar_negociacao(self, src):
        tarefas_pendentes = self.env.listar_tarefas_pendentes()

        if not tarefas_pendentes:
            concluidas = sum(1 for p in self.env.pacotes if p["status"] == "entregue")
            total = len(self.env.pacotes)
            if concluidas == total:
                log_agente(self.my_name, "🎯 Todas as tarefas foram concluídas. Encerrando simulação.", cor="roxo")
                self.monitor.resumo()
                self.wait(2)
                Admin().stop_system()
                return

            log_agente(self.my_name, "Nenhuma tarefa pendente. Aguardando novas demandas...", cor="amarelo")
            self.wait(2)
            self.add(Goal("gerenciar_tarefas"))
            return

        for tarefa in tarefas_pendentes:
            log_agente(self.my_name, f"📦 Iniciando negociação da tarefa {tarefa['id']}", cor="amarelo")
            self.enviar_pedido_proposta(tarefa)
            self.wait(1)

    # ==========================================================
    # ENVIAR PEDIDOS DE PROPOSTA
    # ==========================================================
    def enviar_pedido_proposta(self, tarefa):
        self.propostas_recebidas.clear()
        for robo in self.robos:
            self.send(robo.my_name, achieve, Goal("pedido_proposta", tarefa))
            log_agente(self.my_name, f"📤 Mensagem enviada para {robo.my_name}", cor="roxo")

        log_agente(self.my_name, f"Solicitado custo da tarefa {tarefa['id']} a todos os robôs.", cor="amarelo")
        
    # ==========================================================
    # RECEBER PROPOSTAS
    # ==========================================================
    @pl(gain, Belief("proposta", Any))
    def receber_proposta(self, src, proposta):
        self.propostas_recebidas.append(proposta)
        log_agente(self.my_name, f"📨 Proposta recebida de {proposta['robo']}: custo={proposta['custo']}", cor="branco")

        if len(self.propostas_recebidas) == len(self.robos):
            melhor = min(self.propostas_recebidas, key=lambda x: x["custo"])
            log_agente(self.my_name, f"🏁 Melhor proposta: {melhor['robo']} (custo={melhor['custo']})", cor="verde")
            self.monitor.registrar_tarefa(melhor["custo"])
            self.enviar_resultado_negociacao(melhor)

    # ==========================================================
    # ENVIAR RESULTADOS
    # ==========================================================
    def enviar_resultado_negociacao(self, melhor):
        tarefa_id = melhor["tarefa_id"]
        tarefa = next((t for t in self.env.pacotes if t["id"] == tarefa_id), None)
        if not tarefa:
            return

        self.send(melhor["robo"], tell, Belief("tarefa_aceita", tarefa))
        for p in self.propostas_recebidas:
            if p["robo"] != melhor["robo"]:
                self.send(p["robo"], tell, Belief("proposta_recusada", tarefa_id))

        self.tarefas_em_execucao.append({"tarefa_id": tarefa_id, "robo": melhor["robo"]})
        log_agente(self.my_name, f"✅ Tarefa {tarefa_id} atribuída a {melhor['robo']}", cor="verde")

    # ==========================================================
    # CONFIRMAR CONCLUSÃO
    # ==========================================================
    @pl(gain, Belief("tarefa_concluida", Any))
    def confirmar_conclusao(self, src, tarefa_id):
        """Atualiza estado e exibe progresso quando uma tarefa é concluída."""
        log_agente(self.my_name, f"📬 {src} concluiu a tarefa {tarefa_id}.", cor="verde")

        self.tarefas_em_execucao = [
            t for t in self.tarefas_em_execucao if t["tarefa_id"] != tarefa_id
        ]

        self.monitor.tarefas_concluidas += 1
        total = self.monitor.tarefas_total
        concluidas = self.monitor.tarefas_concluidas
        progresso = (concluidas / total) * 100
        self.monitor.fim_execucao = time()
        tempo_total = self.monitor.fim_execucao - self.monitor.inicio_execucao
        log_agente(self.my_name, f"🕒 Tempo total de execução: {tempo_total:.2f}s", cor="azul")
        log_agente(self.my_name, f"📨 Total de propostas trocadas: {self.monitor.propostas_enviadas}", cor="azul")
        log_agente(
            self.my_name,
            f"📈 Progresso: {concluidas}/{total} tarefas concluídas ({progresso:.1f}%)",
            cor="azul",
        )

        if concluidas < total:
            if not self.simulacao_encerrada:  # 🆕 só continua se não terminou
                self.add(Goal("gerenciar_tarefas"))
        else:
            log_agente(self.my_name, "🏁 Simulação encerrada com sucesso! ✅", cor="roxo")
            self.simulacao_encerrada = True  # 🆕 marca como encerrada
            self.wait(2)
            self.stop_cycle()
