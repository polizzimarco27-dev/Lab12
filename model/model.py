from itertools import combinations

import networkx as nx
from database.dao import DAO

class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        # TODO
        self.G = nx.Graph()
        self._fattori_strada = {"autostrada": 1, "statale": 1.5, "sterrata": 2}

        self._best_path = []  # questi due servono per la ricorsione
        self._best_cost = float("inf")

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        # TODO

        self.G.clear()  # così lo posso richiamare con anni diversi

        mappa_magazzini = {}  # id -> Magazzino, mi serve per le rotte
        for magazzino in DAO.read_all_magazzini():
            mappa_magazzini[magazzino.id] = magazzino

        for row in DAO.read_rotte_fino_anno(year):
            peso = float(row["distanza"]) * self._fattori_strada[row["tipo_strada"]]  # distanza arriva come Decimal
            m1 = mappa_magazzini[row["id_magazzino1"]]
            m2 = mappa_magazzini[row["id_magazzino2"]]
            self.G.add_edge(m1, m2, weight=peso)  # i nodi nascono qui, quindi solo quelli con almeno una rotta

    def get_edges_weight_min_max(self):
        """
        Restituisce min e max peso degli archi nel grafo
        :return: il peso minimo degli archi nel grafo
        :return: il peso massimo degli archi nel grafo
        """
        # TODO

        pesi = []
        for u, v, dati in self.G.edges(data=True):
            pesi.append(dati["weight"])

        if len(pesi) == 0:  # grafo vuoto
            return None, None

        return min(pesi), max(pesi)

    def count_edges_by_threshold(self, soglia):
        """
        Conta il numero di archi con peso < soglia e > soglia
        :param soglia: soglia da considerare nel conteggio degli archi
        :return minori: archi con peso < soglia
        :return maggiori: archi con peso > soglia
        """
        # TODO

        minori = 0
        maggiori = 0
        for u, v, dati in self.G.edges(data=True):
            if dati["weight"] < soglia:
                minori += 1
            elif dati["weight"] > soglia:  # elif: quelli uguali alla soglia non li conto
                maggiori += 1
        return minori, maggiori

    """Implementare la parte di ricerca del cammino minimo"""
    # TODO

    def cammino_minimo_networkx(self, soglia):
        H = nx.Graph()
        for u, v, dati in self.G.edges(data=True):
            if dati["weight"] > soglia:  # tengo solo gli archi sopra soglia
                H.add_edge(u, v, weight=dati["weight"])

        best_path = []
        best_cost = float("inf")

        for u, v in combinations(H.nodes, 2):
            peso_diretto = None
            if H.has_edge(u, v):
                peso_diretto = H[u][v]["weight"]
                H.remove_edge(u, v)  # lo tolgo così il cammino ha per forza almeno 2 archi

            try:
                costo, path = nx.single_source_dijkstra(H, u, v, weight="weight")
                if costo < best_cost:
                    best_cost = costo
                    best_path = path
            except nx.NetworkXNoPath:  # tra u e v non c'è altro modo di arrivare
                pass

            if peso_diretto is not None:
                H.add_edge(u, v, weight=peso_diretto)  # lo rimetto per le coppie dopo

        return best_path

    def cammino_minimo_ricorsivo(self, soglia):
        self._best_path = []
        self._best_cost = float("inf")

        for nodo in self.G.nodes:  # provo a partire da ogni nodo
            self._ricorsione([nodo], 0, soglia)

        return self._best_path

    def _ricorsione(self, parziale, costo, soglia):
        if costo >= self._best_cost:  # pruning: i pesi sono positivi, peggio di così non può andare
            return

        if len(parziale) >= 3:  # almeno 2 archi
            self._best_cost = costo
            self._best_path = list(parziale)  # copia, sennò cambia col pop

        ultimo = parziale[-1]
        for vicino in self.G.neighbors(ultimo):
            peso = self.G[ultimo][vicino]["weight"]
            if peso > soglia and vicino not in parziale:  # niente nodi ripetuti
                parziale.append(vicino)
                self._ricorsione(parziale, costo + peso, soglia)
                parziale.pop()  # backtracking