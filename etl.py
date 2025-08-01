#########ETL.py

import configparser
import psycopg2
from sql_queries import s3copy_table_queries, insert_table_queries

def load_staging_tables(cur, conn):
    """Load data from files in S3 to the staging tables using the queries on the sql_queries.py file"""

    for query in s3copy_table_queries:
        cur.execute(query)
        conn.commit()
    print("Staging tables loaded successfully")

def load_analytics_tables(cur, conn):
    """Insert Data into fact and dimension table with transformation logics mentioned in sql_queries.py file """
   for query in insert_table_queries:
        cur.execute(query)
        conn.commit()
    print("Records are inserted successfully")

def main():
    """Extract songs and events data from S3, transform it using a staging table, and load it into fact and dimensional tables for analysis""" 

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
    cur = conn.cursor()

    load_staging_tables(cur, conn)
    load_analytics_tables(cur, conn)

    conn.close()


if __name__ == "__main__":
    main()
