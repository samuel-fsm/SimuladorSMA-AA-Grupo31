import math


class RedeNeuronal:
    def __init__(self, genoma, num_inputs, num_hidden, num_outputs):
        if hasattr(genoma, "genes"):
            self.genes = genoma.genes
        else:
            self.genes = genoma

        self.num_inputs = num_inputs
        self.num_hidden = num_hidden
        self.num_outputs = num_outputs

        if self.num_hidden <= 0:
            raise ValueError("num_hidden tem de ser > 0.")

        self.tamanho_esperado = self.tamanho_genoma(num_inputs, num_hidden, num_outputs)

        if len(self.genes) != self.tamanho_esperado:
            raise ValueError("Genoma com tamanho errado.")

    @staticmethod
    def tamanho_genoma(num_inputs, num_hidden, num_outputs):
        return (num_inputs * num_hidden) + num_hidden + (num_hidden * num_outputs) + num_outputs

    def _sigmoid(self, x):
        return 1 / (1 + math.exp(-x))

    def _softmax(self, valores):
        m = max(valores)
        exps = []
        for v in valores:
            exps.append(math.exp(v - m))

        s = sum(exps)
        if s == 0:
            return [1.0 / len(valores)] * len(valores)

        probs = []
        for e in exps:
            probs.append(e / s)

        return probs

    def forward(self, inputs):
        if len(inputs) != self.num_inputs:
            raise ValueError(f"Número de inputs errado: {len(inputs)}")

        I = self.num_inputs
        H = self.num_hidden
        O = self.num_outputs

        gene_idx = 0

        pesos_input_hidden = []
        for _ in range(I * H):
            pesos_input_hidden.append(self.genes[gene_idx])
            gene_idx += 1

        bias_hidden = []
        for _ in range(H):
            bias_hidden.append(self.genes[gene_idx])
            gene_idx += 1

        pesos_hidden_output = []
        for _ in range(H * O):
            pesos_hidden_output.append(self.genes[gene_idx])
            gene_idx += 1

        bias_output = []
        for _ in range(O):
            bias_output.append(self.genes[gene_idx])
            gene_idx += 1

        hidden = []

        for h in range(H):
            soma = 0.0
            base = h * I

            for i in range(I):
                soma += pesos_input_hidden[base + i] * inputs[i]

            soma += bias_hidden[h]
            hidden.append(self._sigmoid(soma))

        logits = []

        for o in range(O):
            soma = 0.0
            base = o * H

            for h in range(H):
                soma += pesos_hidden_output[base + h] * hidden[h]

            soma += bias_output[o]
            logits.append(soma)

        probs = self._softmax(logits)

        return tuple(probs)


