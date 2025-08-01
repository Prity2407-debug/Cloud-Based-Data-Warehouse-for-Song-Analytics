import configparser
import psycopg2
from sql_queries import create_table_queries, drop_table_queries


def drop_tables(cur, conn):
    """Delete pre-existing tables to be able to create them from scratch"""
    for query in drop_table_queries:
        cur.execute(query)
        conn.commit()
    print("Tables dropped successfully")
    
def create_tables(cur, conn):
    """Create staging, fact and dimensional tables as mentioned on sql_queries.py file"""
    for query in create_table_queries:
        cur.execute(query)
        conn.commit()
    print("Tables created successfully")

def main():
    """Create db connection, drop any existing tables and create database tables"""

    config = configparser.ConfigParser()
    config.read_file(open('dwh.cfg'))

    
    conn = psycopg2.connect("host={} dbname={} user={} password={} port={}".format(
        config.get('CLUSTER', 'host'),         
        config.get('CLUSTER', 'dwh_db'),       
        config.get('CLUSTER', 'dwh_db_user'),  
        config.get('CLUSTER', 'dwh_db_password'), 
        config.get('CLUSTER', 'dwh_port')      
    ))    
    cur = conn.cursor()
    print('Connected to the Redshift cluster successfully.')

    drop_tables(cur, conn)
    create_tables(cur, conn)
    conn.close()
    print('Connection closed.')

if __name__ == "__main__":
    main()