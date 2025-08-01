#Project 2: Create a Datawarehouse project on Redshift


##Introduction:

Sparkify is a music streaming startup that collects user activity data, such as song plays and user interactions, which is stored in JSON format on Amazon S3. To gain insights from this raw data and support business decision-making, Sparkify needs a structured and scalable analytics solution.

##Goal:

In this project, we built a data warehouse on Amazon Redshift to support Sparkify’s analytical goals. The process involved:
1. Extracting the Raw Data: The log and song metadata files from S3 were loaded into staging tables in Redshift. This raw ingestion stage ensures we have all the available data for further processing.
2. Transforming and Structuring the Data: Using SQL transformations, we cleaned, filtered, and organized the data into a star schema, which consists of a central fact table (fact_songplays) and several dimension tables (dim_users, dim_songs, dim_artists, and dim_time).
3. Enabling Efficient Analytics: This star schema design simplifies and speeds up analytical queries. Sparkify can now easily track user behavior, song popularity, artist trends, and session metrics.

By transforming unstructured S3 data into a structured data warehouse, Sparkify is now equipped to perform complex analytics and derive insights that support user growth, product decisions, and revenue strategies.

##Datasets:

For this project, we have two datasets that resides in S3. Here are the S3 links for each:

-Song data: s3://udacity-dend/song_data
-Log data: s3://udacity-dend/log_data
-Log data json path: s3://udacity-dend/log_json_path.json


##Implementation Steps:

Below are steps taken to build each component of this project.

###Create Cluster:

1. Create a IAM role and attach policy which has read access to S3 and store the AWS secret key and password in dwh.cfg file.
2. Create a Redshift cluster with the details of cluster.
3. Modifying the security group with public access.
4. Initialize AWS clients and resources - IAM, S3, Redshift,EC2
5. This is written in create_cluster.py


###Creating Schema and Tables and connecting to the database:

1. Creating table schemas, write SQL queries to create Fact and Dimension tables.
2. SQL statements for creating all the tables are written in sql_queries.py file.
3. Make sure of dropping all the tables so that when we rerun the SQL queries it allows to recreate the tables.
4. Drop tables -  reset the database and test the ETL pipeline.
5. Complete the logic in create_tables.py to connect to the database and create these tables
6. In create_tables.py file - we run the SQL queries
   - Create DB connection
   - Drop the tables and
   - Create tables

###Extract data from source files and load it into the datawarehouse tables:

1. In sql_queries.py file create staging tables for events and songs.
2. Drop the stagings tables - to reset the database and test the ETL pipeline
3. write the logic to copy the data from s3 tables for events and songs tables.
4. Write Insert queries insert data from staging table to Star schemas.
5. Insert queries needs to have the transformation logics to load data from staging to star schema tables. Logics like removing duplicate data and cleaning data.
6. In etl.py file run the logic to create staging tables and inserting data to the target tables.

###Final tables created would be:
1. Fact Table:

     a. songplays - records in event data associated with song plays i.e. records with page NextSong
     b. songplay_id, start_time, user_id, level, song_id, artist_id, session_id, location, user_agent

2. Dimension Tables:

     a. users - users in the app
        - user_id, first_name, last_name, gender, level

     b. songs - songs in music database
        - song_id, title, artist_id, year, duration

     c. artists - artists in music database
        - artist_id, name, location, latitude, longitude

     d. time - timestamps of records in songplays broken down into specific units
        - start_time, hour, day, week, month, year, weekday



###Perform Analysis on the tables and compare the results on staging tables and the star schema:
1. Get count of all the tables
2. Songs played for max duration and its users
3. Query song record from staging_songs table
4. Query song record from songs table (to verify match with record above)
5. Calculate time taken by sql query for song record in staging and star schema tables
6. Query for most popular artist
7. Query for most popular song
8. These query to run the entire ETL process is in analysis.ipynb file.

###Delete Cluster:

1. We delete the cluster and Remove the IAM Policy attached.
2. we create a different file to call the Delete cluster in delete_cluster.py, this  will be deleted once we have completed whole ETL process.
