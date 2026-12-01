import streamlit as st
import mysql.connector


def get_connection():
    cfg = st.secrets["mysql"]
    return mysql.connector.connect(
        host=cfg["host"],
        user=cfg["user"],
        password=cfg["password"],
        database=cfg["database"],
    )


def run_query(sql, params=None):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute(sql, params or ())
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def call_procedure(name, params=()):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.callproc(name, params)
    rows = []
    for result in cur.stored_results():
        rows = result.fetchall()
    cur.close()
    conn.close()
    return rows