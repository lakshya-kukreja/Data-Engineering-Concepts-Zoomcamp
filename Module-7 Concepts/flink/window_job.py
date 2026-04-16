import os
from pathlib import Path
from pyflink.datastream import StreamExecutionEnvironment
from pyflink.table import StreamTableEnvironment, EnvironmentSettings

def main():
    # --- 1. Environment Setup ---
    env = StreamExecutionEnvironment.get_execution_environment()
    settings = EnvironmentSettings.new_instance().in_streaming_mode().build()
    t_env = StreamTableEnvironment.create(env, environment_settings=settings)

    kafka_jar_name = "flink-sql-connector-kafka-4.0.1-2.0.jar"
    json_jar_name = "flink-json-2.2.0.jar"
    jdbc_core_jar_name = "flink-connector-jdbc-core-4.0.0-2.0.jar"
    jdbc_postgres_jar_name = "flink-connector-jdbc-postgres-4.0.0-2.0.jar"
    postgresql_driver_name = "postgresql-42.7.2.jar" 

    current_dir = Path(__file__).parent.resolve()

    jar_paths = [
        (current_dir / kafka_jar_name).as_uri(),
        (current_dir / json_jar_name).as_uri(),
        (current_dir / jdbc_core_jar_name).as_uri(),
        (current_dir / jdbc_postgres_jar_name).as_uri(),
        (current_dir / postgresql_driver_name).as_uri()
    ]

    t_env.get_config().get_configuration().set_string(
        "pipeline.jars", ";".join(jar_paths) 
    )

    print("Environment Setup Complete, Now Building the pipeline...")

    # --- 2. The Source (Connecting to Redpanda) ---
    # this is the piece of code that actually connects to the redpanda and creates a table and in that too fteches the data producer by producer.py
    source_ddl = """
        CREATE TABLE taxi_trips(
            VendorID DOUBLE,
            lpep_pickup_datetime STRING,
            lpep_dropoff_datetime STRING,
            trip_distance DOUBLE,
            total_amount DOUBLE,
            pickup_time AS TO_TIMESTAMP(lpep_pickup_datetime, 'yyyy-MM-dd HH:mm:ss'),
            WATERMARK FOR pickup_time AS pickup_time - INTERVAL '15' SECONDS
        ) WITH (
            'connector' = 'kafka',
            'topic' = 'green-trips',
            'properties.bootstrap.servers' = 'localhost:9092',
            'properties.group.id' = 'taxi-group-window-1',
            'scan.startup.mode' = 'earliest-offset',
            'scan.watermark.idle-timeout' = '2000',
            'format' = 'json'
        )
    """
    t_env.execute_sql(source_ddl)

    # --- 3. The Sink (PostgreSQL) ---
    sink_ddl = """
        CREATE TABLE postgres_sink(
            window_start TIMESTAMP(3),
            window_end TIMESTAMP(3),
            total_revenue DOUBLE
        ) WITH (
            'connector' = 'jdbc',
            'url' = 'jdbc:postgresql://localhost:5432/taxi_db',
            'table-name' = 'windowed_revenue',   
            'username' = 'root',
            'password' = 'root' 
        )
    """
    t_env.execute_sql(sink_ddl)
    
    print("Starting the Stream Processing Job...")

    # --- 4. The Transformation Logic ---
    t_env.execute_sql("""
        INSERT INTO postgres_sink
        SELECT 
            TUMBLE_START(pickup_time, INTERVAL '3' MINUTE) AS window_start,
            TUMBLE_END(pickup_time, INTERVAL '3' MINUTE) AS window_end,
            SUM(total_amount) AS total_revenue
        FROM taxi_trips
        GROUP BY
            TUMBLE(pickup_time, INTERVAL '3' MINUTE)
    """).wait()

if __name__ == '__main__':
    main()