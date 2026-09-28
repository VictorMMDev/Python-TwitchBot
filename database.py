"""
poner with sqlite3.connect("database.db") as conn: por si peta mientras actua q no se quede la conexion abierta

"""
import sqlite3
import datetime


def initialisedb():
    # Create a connection to the database (or create it if it doesn't exist)
    try:
        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()  # Create a cursor object
        cursor.execute(""" CREATE TABLE IF NOT EXISTS tokens
            (id TEXT PRIMARY KEY,
            tokenaccess TEXT NOT NULL,
            tokenrefresh TEXT NOT NULL,
            date TEXT NOT NULL)""" )

        cursor.execute(""" CREATE TABLE IF NOT EXISTS pointrewards
            (twitchid TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            image TEXT,
            sound TEXT,
            video TEXT,
            duration REAL NOT NULL,
            x INT NOT NULL,
            y INT NOT NULL,
            width INT NOT NULL,
            height INT NOT NULL,
            enabled INTEGER NOT NULL)""" )

        cursor.execute(""" CREATE TABLE IF NOT EXISTS chatandcommands
            (name TEXT PRIMARY KEY,
            response TEXT NOT NULL,
            enabled INTEGER NOT NULL)""" )

        
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error on database setup {e}.")

def loadtokens(id):
    try:
        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()  # Create a cursor object
        cursor.execute(""" SELECT tokenaccess, tokenrefresh
            FROM tokens
            WHERE id = ?
            """, (id,))
        tokens = cursor.fetchone()

        conn.close()
        return tokens
    except Exception as e:
        print(f"Error while loading tokens(database) {e}.")
        return None

def inserttokens(id,tokenaccess,tokenrefresh):
    try:
        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()  # Create a cursor object
        cursor.execute(""" INSERT INTO tokens
            (id, tokenaccess, tokenrefresh, date)
            VALUES (?, ?, ?, ?)
            """, (id, tokenaccess, tokenrefresh, datetime.datetime.now()))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error while inserting tokens(database) {e}")


def updatetokens(id,tokenaccess,tokenrefresh):
    try:
        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()  # Create a cursor object

        cursor.execute(""" UPDATE tokens
            SET tokenaccess = ?, tokenrefresh = ?, date = ?
            WHERE id = ?
            """, (tokenaccess, tokenrefresh, datetime.datetime.now(), id ))

        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error while updating tokens(database) {e}.")



def loadpointsreward(id):
    try:
        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()  # Create a cursor object
        cursor.execute(""" SELECT image, sound, video, duration, x, y, width, height, name
            FROM pointrewards
            WHERE twitchid = ? AND enabled = 1
            """, (id,))
        media = cursor.fetchone()

        conn.close()
        return media
    except Exception as e:
        print(f"Error while loading points rewards(database) {e}.")
        return None




def chatorcommands(name):
    try:
        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()  # Create a cursor object
        cursor.execute(""" SELECT response
            FROM chatandcommands
            WHERE name = ? AND enabled = 1
            """, (name,))
        response = cursor.fetchone()
        
        conn.close()
        return response
    except Exception as e:
        print(f"Error while getting chat or commands(database) {e}.")
        return None



def getallfromtable(database):
    try:
        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()  # Create a cursor object
        cursor.execute(f"SELECT * FROM {database}")
        response = cursor.fetchall()
        colnames = [description[0] for description in cursor.description]

        conn.close()
        return response, colnames
    except Exception as e:
        print(f"Error while getting DB data(database) {e}.")
        return None


def addtotable(table, values):
    try:
        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        placeholders = ""

        for value in values:
            placeholders += "?, "
        placeholders = placeholders[:-2] #Erase the las 2 characters

        cursor.execute(f"INSERT INTO {table} VALUES ({placeholders})", values)

        conn.commit()
        conn.close()

    except Exception as e:
        print(f"Error while adding to {table}: {e}.")


def erasefromtable(table, primarykey, value):
    try:
        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute(
            f"DELETE FROM {table} WHERE {primarykey} = ?",
            (value,)
        )

        conn.commit()
        conn.close()

    except Exception as e:
        print(f"Error while erasing from {table}: {e}.")



def randommedia():
    try:
        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()  # Create a cursor object
        cursor.execute(""" SELECT image, sound, video, duration, x, y, width, height
            FROM pointrewards
            WHERE enabled = 1
            AND name NOT LIKE "randommedia"
            ORDER BY RANDOM()
            LIMIT 1
            """)
        media = cursor.fetchone()

        conn.close()
        return media
    except Exception as e:
        print(f"Error while selecting random media(database) {e}.")
        return None