import sqlite3
import pandas as pd
import streamlit as st
import os

class DatabaseManager:
    """
    Manages SQLite database connections and table operations.
    """
    def __init__(self, db_name="ghmc_grievance.db"):
        self.db_name = db_name
        self.init_db()

    def get_connection(self):
        """Returns a database connection."""
        return sqlite3.connect(self.db_name, check_same_thread=False)

    def init_db(self):
        """Initializes the database/tables if they don't exist."""
        conn = self.get_connection()
        c = conn.cursor()
        
        # Users Table
        c.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                password TEXT NOT NULL,
                email TEXT,
                role TEXT NOT NULL CHECK(role IN ('Citizen', 'Admin'))
            )
        ''')
        
        # Complaints Table
        c.execute('''
            CREATE TABLE IF NOT EXISTS complaints (
                ticket_id TEXT PRIMARY KEY,
                username TEXT NOT NULL,
                text TEXT,
                address TEXT,
                image_path TEXT,
                latitude REAL,
                longitude REAL,
                ward TEXT,
                category TEXT,
                urgency TEXT,
                explanation TEXT,
                department TEXT,
                status TEXT DEFAULT 'New',
                phone TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(username) REFERENCES users(username)
            )
        ''')
        
        conn.commit()
        conn.close()

    def execute_query(self, query, params=()):
        """Executes a write query (INSERT, UPDATE, DELETE)."""
        conn = self.get_connection()
        c = conn.cursor()
        try:
            c.execute(query, params)
            conn.commit()
            return True
        except sqlite3.Error as e:
            st.error(f"Database Error: {e}")
            return False
        finally:
            conn.close()

    def fetch_data(self, query, params=()):
        """Executes a read query and returns a DataFrame."""
        conn = self.get_connection()
        try:
            df = pd.read_sql_query(query, conn, params=params)
            return df
        except Exception as e:
            st.error(f"Fetch Error: {e}")
            return pd.DataFrame()
        finally:
            conn.close()
