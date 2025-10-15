from maspy import *
from random import randint

class Armazem(Environment):
    """
    Ambiente que representa um armazém logístico.
    Contém pacotes (tarefas) e monitora a posição dos robôs entregadores.
    """

    def __init__(self, env_name="Armazem"):
        super().__init__(env_name)
        self.linhas, self.colunas = (5, 5)
        self.num_tarefas = 3

        # Cria percepts iniciais: pacotes a serem entregues
        self.pacotes = []
        for i in range(1, self.num_tarefas + 1):
            origem = (randint(0, self.linhas - 1), randint(0, self.colunas - 1))
            destino = (randint(0, self.linhas - 1), randint(0, self.colunas - 1))
            pacote = {"id": i, "origem": origem, "destino": destino, "status": "pendente"}
            self.pacotes.append(pacote)
            self.create(Percept("tarefa", pacote))

        self.print(f"Armazém '{env_name}' iniciado com {self.num_tarefas} tarefas.")

    # ---------------------------------------------------------
    # Movimentação
    # ---------------------------------------------------------
    def movimentar(self, posicao_atual, direcao):
        x, y = posicao_atual
        if direcao == "up": x = max(0, x - 1)
        elif direcao == "down": x = min(self.linhas - 1, x + 1)
        elif direcao == "left": y = max(0, y - 1)
        elif direcao == "right": y = min(self.colunas - 1, y + 1)
        return x, y

    # ---------------------------------------------------------
    # Ações do ambiente
    # ---------------------------------------------------------
    def coletar_pacote(self, agt, id_pacote):
        for p in self.pacotes:
            if p["id"] == id_pacote and p["status"] == "pendente":
                p["status"] = "em_transporte"
                self.print(f"{agt} coletou pacote {id_pacote} na posição {p['origem']}.")
                self.change(Percept("tarefa", Any), p)
                return True
        self.print(f"{agt} tentou coletar o pacote {id_pacote}, mas não estava disponível.")
        return False

    def entregar_pacote(self, agt, id_pacote):
        for p in self.pacotes:
            if p["id"] == id_pacote and p["status"] == "em_transporte":
                p["status"] = "entregue"
                self.print(f"{agt} entregou o pacote {id_pacote} em {p['destino']}.")
                self.change(Percept("tarefa", Any), p)
                return True
        self.print(f"{agt} tentou entregar o pacote {id_pacote}, mas não estava em transporte.")
        return False

    def listar_tarefas_pendentes(self):
        return [p for p in self.pacotes if p["status"] == "pendente"]
