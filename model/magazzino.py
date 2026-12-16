from dataclasses import dataclass

@dataclass
class Magazzino:
    id: int
    nome: str
    citta: str
    superficie: int
    capienza: int
    attivo: bool

    def __eq__(self, other):
        return isinstance(other, Magazzino) and self.id == other.id

    def __str__(self):
        return f"{self.nome}"

    def __repr__(self):
        return f"{self.nome}"

    def __hash__(self):  # serve per usarlo come nodo del grafo
        return hash(self.id)