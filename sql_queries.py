import configparser


# CONFIG
config = configparser.ConfigParser()
config.read('dwh.cfg')

# DROP TABLES

users_drop = "DROP TABLE IF EXISTS dim_users;"
songs_drop = "DROP TABLE IF EXISTS dim_songs;"
artist_drop = "DROP TABLE IF EXISTS dim_artist;"
time_drop = "DROP TABLE IF EXISTS dim_time;"
songplays_drop = "DROP TABLE IF EXISTS fact_songplays;"
staging_events_drop = "DROP TABLE IF EXISTS staging_events_create CASCADE;"
staging_songs_drop = "DROP TABLE IF EXISTS staging_songs_create CASCADE;"


# CREATE TABLES

users_create = ("""CREATE TABLE IF NOT EXISTS dim_users
(
  user_id      integer PRIMARY KEY     sortkey,
  first_name   varchar(45) NOT NULL,
  last_name    varchar(45) NOT NULL,
  gender       varchar(1),
  level        varchar(10) NOT NULL                              
)diststyle ALL;
""")

songs_create = ("""CREATE TABLE IF NOT EXISTS dim_songs
(
  song_id     varchar(50) PRIMARY KEY      sortkey,
  title       varchar NOT NULL,
  artist_id   varchar(50) NOT NULL,
  year        INTEGER,
  duration    FLOAT                             
)diststyle ALL;
""")

artist_create = ("""CREATE TABLE IF NOT EXISTS dim_artist
(
  artist_id     varchar(50) PRIMARY KEY      sortkey,
  name          varchar NOT NULL,
  location      varchar(500),
  latitude      FLOAT,
  longitude     FLOAT                              
)diststyle ALL;
""")


time_create = ("""CREATE TABLE IF NOT EXISTS dim_time
(
  start_time     TIMESTAMP PRIMARY KEY      sortkey,
  hour          INTEGER,
  day           INTEGER,
  week          INTEGER,
  month         INTEGER,
  year          INTEGER,
  weekday       INTEGER
)diststyle ALL;
""")


songplays_create = ("""CREATE TABLE IF NOT EXISTS fact_songplays
(
  songplay_id   integer IDENTITY(0,1) PRIMARY KEY      sortkey,
  start_time     TIMESTAMP NOT NULL,      
  user_id       INTEGER NOT NULL                       distkey,
  level         varchar(10) NOT NULL,
  song_id       varchar(50) NOT NULL,
  artist_id     varchar(50) NOT NULL,
  session_id    INTEGER NOT NULL,
  location      varchar(500),
  user_agent    varchar(500) NOT NULL
);
""")


staging_events_create = ("""CREATE TABLE IF NOT EXISTS staging_events
(
  artist            varchar(500),
  auth              varchar(50),      
  firstName         varchar(50),
  gender            varchar(1),
  itemInSession     INTEGER,
  lastName          varchar(50),
  length            FLOAT,
  level             varchar(10),
  location          varchar(500),
  method            varchar(10),
  page              varchar(50),
  registration      BIGINT,
  sessionId         INTEGER,
  song              varchar(500),
  status            INTEGER,
  ts                BIGINT,
  userAgent         varchar(500),
  userId            INTEGER
);
""")

staging_songs_create = ("""CREATE TABLE IF NOT EXISTS staging_songs
(
  num_songs            INTEGER,
  artist_id            varchar,      
  artist_latitude      FLOAT,
  artist_longitude     FLOAT,
  artist_location      varchar,
  artist_name          varchar,
  song_id              varchar,
  title                varchar,
  duration             FLOAT,
  year                 INTEGER
);
""")



# STAGING TABLES

staging_events_copy = ("""
    COPY staging_events
    FROM '{}'
    CREDENTIALS 'aws_iam_role={}'
    REGION 'us-west-2'
    FORMAT AS JSON '{}';
    """).format(config['S3']['log_data'], config['IAM_ROLE']['arn'], config['S3']['log_jsonpath'])

staging_songs_copy = ("""
    COPY staging_songs
    FROM '{}'
    CREDENTIALS 'aws_iam_role={}'
    REGION 'us-west-2'
    FORMAT AS JSON 'auto';
    """).format(config['S3']['song_data'], config['IAM_ROLE']['arn'])

# FINAL TABLES

users_insert = ("""INSERT INTO dim_users (user_id, first_name, last_name, gender, level)
                  (Select distinct userId,      
                                   firstName,   
                                   lastName,   
                                   gender,      
                                   level                                      
                                   from staging_events where userId is not null);
""")


songs_insert = ("""INSERT INTO dim_songs (song_id, title, artist_id, year, duration)
                  (Select distinct song_id,      
                                   title,      
                                   artist_id,      
                                   year,
                                   duration
                                   from staging_songs where song_id is not null);
""")


artist_insert = ("""INSERT INTO dim_artist (artist_id, name, location, latitude, longitude)
                  (Select distinct artist_id,      
                                   artist_name,      
                                   artist_location,      
                                   artist_latitude,
                                   artist_longitude
                                   from staging_songs where artist_id is not null);
""")

time_insert = ("""INSERT INTO dim_time (start_time, hour, day, week, month, year, weekday)
                  (Select distinct
                    TIMESTAMP 'epoch' + ts * interval '1 second' AS start_time,
                    EXTRACT (hour FROM start_time),
                    EXTRACT (day FROM start_time),
                    EXTRACT (week FROM start_time),
                    EXTRACT (month FROM start_time),
                    EXTRACT (year FROM start_time),
                    EXTRACT (weekday FROM start_time)
                    from staging_events WHERE ts IS NOT NULL);
""")

songplays_insert = ("""INSERT INTO fact_songplays (start_time, user_id, level, song_id, artist_id, session_id, location, user_agent)
                       (Select distinct
                        TIMESTAMP 'epoch' + et.ts * interval '1 second' AS start_time,
                        et.userId        AS user_id,
                        et.level         AS level,
                        ss.song_id       AS song_id,
                        ss.artist_id     AS artist_id,
                        et.sessionId     AS session_id,
                        et.location      AS location,
                        et.userAgent     AS user_agent
                        from staging_events et 
                        JOIN staging_songs ss on (et.song = ss.title AND et.artist = ss.artist_name));
""")



# QUERY LISTS

drop_table_queries = [users_drop, songs_drop, artist_drop, time_drop, songplays_drop, staging_events_drop,staging_songs_drop]
create_table_queries = [users_create, songs_create, artist_create, time_create, songplays_create,staging_events_create,staging_songs_create]
s3copy_table_queries = [staging_events_copy, staging_songs_copy]
insert_table_queries = [users_insert, songs_insert, artist_insert, time_insert, songplays_insert]

