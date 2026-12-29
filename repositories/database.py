import psycopg2
import streamlit as st


def connect():
    return psycopg2.connect(st.secrets["databaseurl"])
