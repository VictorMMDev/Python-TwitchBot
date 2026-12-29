import sqlite3
import datetime


def initialisedb():
    # Create a connection to the database (or create it if it doesn't exist).
    try:
        with sqlite3.connect("database.db") as conn:
            cursor = conn.cursor()  # Create a cursor object.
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

            cursor.execute(""" CREATE TABLE IF NOT EXISTS settings
                (name TEXT PRIMARY KEY,
                value TEXT NOT NULL)""" )

        conn.close()
    except Exception as e:
        print(f"Error on database setup {e}.")

def loadtokens(id):
    try:
        with sqlite3.connect("database.db") as conn:
            cursor = conn.cursor()  # Create a cursor object.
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
        with sqlite3.connect("database.db") as conn:
            cursor = conn.cursor()  # Create a cursor object.
            cursor.execute(""" INSERT INTO tokens
                (id, tokenaccess, tokenrefresh, date)
                VALUES (?, ?, ?, ?)
                """, (id, tokenaccess, tokenrefresh, datetime.datetime.now()))

        conn.close()
    except Exception as e:
        print(f"Error while inserting tokens(database) {e}")


def updatetokens(id,tokenaccess,tokenrefresh):
    try:
        with sqlite3.connect("database.db") as conn:
            cursor = conn.cursor()  # Create a cursor object.

            cursor.execute(""" UPDATE tokens
                SET tokenaccess = ?, tokenrefresh = ?, date = ?
                WHERE id = ?
                """, (tokenaccess, tokenrefresh, datetime.datetime.now(), id ))

        conn.close()
    except Exception as e:
        print(f"Error while updating tokens(database) {e}.")



def loadpointsreward(id):
    try:
        with sqlite3.connect("database.db") as conn:
            cursor = conn.cursor()  # Create a cursor object.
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
        with sqlite3.connect("database.db") as conn:
            cursor = conn.cursor()  # Create a cursor object.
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
        with sqlite3.connect("database.db") as conn:
            cursor = conn.cursor()  # Create a cursor object.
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
        with sqlite3.connect("database.db") as conn:
            cursor = conn.cursor()

            placeholders = ""

            for value in values:
                placeholders += "?, "
            placeholders = placeholders[:-2] # Erase the last 2 characters.

            cursor.execute(f"INSERT INTO {table} VALUES ({placeholders})", values)

        conn.close()

    except Exception as e:
        print(f"Error while adding to {table}: {e}.")
        return str(e)


def erasefromtable(table, primarykey, value):
    try:
        with sqlite3.connect("database.db") as conn:
            cursor = conn.cursor()

            cursor.execute(
                f"DELETE FROM {table} WHERE {primarykey} = ?",
                (value,)
            )

        conn.close()

    except Exception as e:
        print(f"Error while erasing from {table}: {e}.")
        return str(e)



def randommedia():
    try:
        with sqlite3.connect("database.db") as conn:
            cursor = conn.cursor()  # Create a cursor object.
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




def getsetting(name, default):
    try:
        with sqlite3.connect("database.db") as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT value FROM settings WHERE name = ?", (name,))
            response = cursor.fetchone()

        conn.close()

        if response is None:
            return default
        return response[0]
    except Exception as e:
        print(f"Error while loading setting {name}(database) {e}.")
        return default

def savesetting(name, value):
    try:
        with sqlite3.connect("database.db") as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT OR REPLACE INTO settings VALUES (?, ?)", (name, value))

        conn.close()
    except Exception as e:
        print(f"Error while saving setting {name}(database) {e}.")
        return str(e)