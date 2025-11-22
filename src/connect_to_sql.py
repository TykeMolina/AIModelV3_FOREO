#This code generates the tables dimensions on the database, if the database already has data, this code is not
#necessary, also, it contains non-real data.
#This was not the first version of the code.

import psycopg2
from typing import List, Tuple, Optional


class WellnessDatabase:

    #The paramaters can be different, be sure this are the parameters on the database
    def __init__(self, host="localhost", dbname="postgres", user="postgres", password="FOREO", port=5432):
        self.connection_params = {
            "host": host,
            "dbname": dbname,
            "user": user,
            "password": password,
            "port": port
        }
        self.conn = None
        self.cur = None
        self.is_connected = False

    def connect(self) -> bool:
        try:
            self.conn = psycopg2.connect(**self.connection_params)
            self.cur = self.conn.cursor()
            self.is_connected = True
            print("Successful connection") #Debugging
            return True
        except Exception as e:
            print(f"Connection error: {e}") #Debugging
            self.is_connected = False
            return False

    #Execute a query that doesn't return data (BE CAREFUL WITH THIS, as it mentions it does not return data)
    #Just use it to know if connection is established
    def execute_query(self, query: str, params: Optional[tuple] = None) -> bool:
        if not self.is_connected:
            print("Not connected to database") #Debugging
            return False

        try:
            if params:
                self.cur.execute(query, params)
            else:
                self.cur.execute(query)
            self.conn.commit()
            return True
        except Exception as e:
            print(f" Query error: {e}")
            self.conn.rollback()
            return False

    #Execute a SELECT query
    def fetch_query(self, query: str, params: Optional[tuple] = None) -> Optional[List[Tuple]]:
        if not self.is_connected:
            print("Not connected to database") #Debugging
            return None

        try:
            if params:
                self.cur.execute(query, params)
            else:
                self.cur.execute(query)
            return self.cur.fetchall()
        except Exception as e:
            print(f" Query error: {e}") #Debugging
            return None

    #Close DB connection
    def close(self):
        if self.cur:
            self.cur.close()
        if self.conn:
            self.conn.close()
        self.is_connected = False
        print(" Connection closed") #Debugging

    #To avoid making new connections in every query
    def __enter__(self):
        self.connect()
        return self

    #To avoid closing connection in every change
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()