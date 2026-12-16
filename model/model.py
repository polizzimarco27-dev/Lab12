import networkx as nx
from database.dao import DAO

class Model:
    def __init__(self):
        """Definire le strutture dati utili"""
        # TODO
        self._lista_magazzini = []
        self._dizionario_magazzini = {}  # id -> Magazzino, mi serve per le rotte
        self.G = nx.Graph()
        self._fattori_strada = {"autostrada": 1, "statale": 1.5, "sterrata": 2}

    def build_weighted_graph(self, year: int):
        """
        Costruisce il grafo pesato dei magazzini considerando solo le rotte con campo `anno` <= year passato
        come argomento.
        Il peso del grafo è dato dal prodotto "distanza * fattore_strada"
        """
        # TODO

        if len(self._lista_magazzini) == 0:  # magazzini non ancora letti
            self._lista_magazzini = DAO.read_all_magazzini()
            for m in self._lista_magazzini:
                self._dizionario_magazzini[m.id] = m

        self.G.clear()  # così lo posso richiamare con anni diversi

        rotte = DAO.read_rotte_fino_anno(year)
        for r in rotte:
            peso = float(r["distanza"]) * self._fattori_strada[r["tipo_strada"]]  # distanza arriva come Decimal
            m1 = self._dizionario_magazzini[r["id_magazzino1"]]
            m2 = self._dizionario_magazzini[r["id_magazzino2"]]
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
        H = nx.Graph()  # copia del grafo con solo gli archi sopra soglia
        for u, v, dati in self.G.edges(data=True):
            if dati["weight"] > soglia:
                H.add_edge(u, v, weight=dati["weight"])

        miglior_cammino = []
        miglior_costo = float("inf")

        nodi = list(H.nodes)
        for i in range(0, len(nodi)):  # ogni coppia di nodi una volta sola
            for j in range(i + 1, len(nodi)):
                u = nodi[i]
                v = nodi[j]

                peso_diretto = None
                if H.has_edge(u, v):
                    peso_diretto = H[u][v]["weight"]
                    H.remove_edge(u, v)  # senza l'arco diretto il cammino ha per forza almeno 2 archi

                if nx.has_path(H, u, v):
                    costo, cammino = nx.single_source_dijkstra(H, u, v, weight="weight")
                    if costo < miglior_costo:
                        miglior_costo = costo
                        miglior_cammino = cammino

                if peso_diretto is not None:
                    H.add_edge(u, v, weight=peso_diretto)  # lo rimetto per le coppie dopo

        return miglior_cammino

    def cammino_minimo_ricorsivo(self, soglia):
        miglior_cammino = []  # resta vuota se non c'è nessun cammino valido
        miglior_costo = float("inf")

        def ricorsione(parziale, costo):
            nonlocal miglior_cammino, miglior_costo

            if costo >= miglior_costo:  # pruning: senza questo i cammini esplodono, e i pesi sono positivi
                return

            if len(parziale) >= 3:  # almeno 2 archi
                miglior_cammino = list(parziale)  # copia, sennò cambia col pop
                miglior_costo = costo

            ultimo = parziale[-1]
            for vicino in self.G.neighbors(ultimo):
                peso = self.G[ultimo][vicino]["weight"]
                if peso > soglia and vicino not in parziale:  # niente nodi ripetuti
                    parziale.append(vicino)
                    ricorsione(parziale, costo + peso)
                    parziale.pop()  # backtracking

        for nodo in self.G.nodes:  # parto da ogni nodo
            ricorsione([nodo], 0)

        return miglior_cammino