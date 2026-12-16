from database.DB_connect import DBConnect
from model.magazzino import Magazzino

class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """
    # TODO

    @staticmethod
    def read_all_magazzini():
        conn = DBConnect.get_connection()
        try:
            cursor = conn.cursor(dictionary=True)
            try:
                cursor.execute("SELECT id, nome, citta, superficie, capienza, attivo "
                               "FROM magazzino ORDER BY id")
                result = []
                for row in cursor:
                    result.append(Magazzino(**row))  # le chiavi coincidono coi campi della classe
                return result
            finally:
                cursor.close()
        finally:
            conn.close()

    @staticmethod
    def read_rotte_fino_anno(anno):
        conn = DBConnect.get_connection()
        try:
            cursor = conn.cursor(dictionary=True)
            try:
                cursor.execute("SELECT id_magazzino1, id_magazzino2, distanza, tipo_strada "
                               "FROM rotta "
                               "WHERE anno <= %s", (anno,))  # <= perché l'anno è compreso
                result = []
                for row in cursor:
                    result.append(row)
                return result
            finally:
                cursor.close()
        finally:
            conn.close()
