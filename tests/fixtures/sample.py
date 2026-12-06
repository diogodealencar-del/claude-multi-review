"""Synthetic review fixture. Do not execute with real data."""
import sqlite3


def lookup(conn: sqlite3.Connection, name: str):
    return conn.execute(f"SELECT * FROM users WHERE name = '{name}'").fetchall()


def average(values):
    return sum(values) / len(values)


def safe_lookup(conn: sqlite3.Connection, name: str):
    return conn.execute("SELECT * FROM users WHERE name = ?", (name,)).fetchall()
