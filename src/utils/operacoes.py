import json
import os

class Operacoes:


    def armazena_qtable_agente_rl(self, agente, filename="q_table.json"):
        q_table_armazenada = {}

        for estado_tuplo, accoes in agente.q_table.items():
            chave_str = ",".join(map(str, estado_tuplo))
            q_table_armazenada[chave_str] = accoes

        dados = {
            "epsilon": agente.epsilon,
            "q_table": q_table_armazenada
        }

        try:
            with open(filename, "w") as file:
                json.dump(dados, file, indent=4)
            print(f"Agente RL armazenado com sucesso! {filename}")

        except Exception as e:
            print(f"Erro ao guardar o agente RL: {e}")

    def carrega_qtable_agente_rl(self, agente, filename="q_table.json"):
        if not os.path.exists(filename):
            print(f"Ficheiro não encontrado. O Agente vai começar do início.")
            return False
        try:
            with open(filename, "r") as file:
                dados = json.load(file)

            q_table_original = {}
            for estado_str, accoes in dados["q_table"].items():
                if estado_str:
                    estado_tuplo = tuple(map(int, estado_str.split(',')))
                    q_table_original[estado_tuplo] = accoes

            agente.q_table = q_table_original

            print(f"Agente RL carregado com sucesso! {len(agente.q_table)} agentes conhecidos!")
            return True
        except Exception as e:
            print(f"Erro ao carregar o agente: {e}")
            return False



    def armazena_top_genoma(self, genoma, arquitetura, filename="top_genoma.json"):

        if hasattr(genoma, "genes"):
            lista_genes = genoma.genes
        else:
            lista_genes = genoma

        dados = {
            "arquitetura": arquitetura,
            "genoma": lista_genes
        }

        try:
            with open(filename, "w") as file:
                json.dump(dados, file, indent=4)
            print(f"Melhor genoma armazenado com sucesso! {filename}")

        except Exception as e:
            print(f"Erro ao guardar o genoma: {e}")

    def carrega_top_genoma(self, filename="top_genoma.json"):
        if not os.path.exists(filename):
            print(f"Ficheiro não encontrado")
            return None, None

        try:
            with open(filename, "r") as file:
                dados = json.load(file)
            print(f"Genoma carregado {filename}")
            return dados["genoma"], dados["arquitetura"]
        except Exception as e:
            print(f"Erro ao carregar o genoma: {e}")
            return None, None