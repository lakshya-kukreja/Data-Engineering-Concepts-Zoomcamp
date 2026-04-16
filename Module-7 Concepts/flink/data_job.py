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

    # Get the current directory
    current_dir = Path(__file__).parent.resolve()
    
    # Inject ALL JARs into the pipeline
    json_jar_paths = [
        (current_dir / kafka_jar_name).as_uri(),
        (current_dir / json_jar_name).as_uri(),
        (current_dir / jdbc_core_jar_name).as_uri(),
        (current_dir / jdbc_postgres_jar_name).as_uri(),
        (current_dir / postgresql_driver_name).as_uri()
    ]


    # Inject JARs into the pipeline
    t_env.get_config().get_configuration().set_string(
        "pipeline.jars", ";".join(json_jar_paths)
    )

    print("Flink Environment setup complete. Building the pipeline...")

    # --- 2. The Source (Connecting to Redpanda) ---
    source_ddl = """
        CREATE TABLE taxi_trips (
            VendorID DOUBLE,
            lpep_pickup_datetime STRING,
            lpep_dropoff_datetime STRING,
            trip_distance DOUBLE,
            total_amount DOUBLE
        ) WITH (
            'connector' = 'kafka',
            'topic' = 'green-trips',
            'properties.bootstrap.servers' = 'localhost:9092',
            'properties.group.id' = 'taxi-group-1',
            'scan.startup.mode' = 'earliest-offset',
            'format' = 'json'
        )
    """
    t_env.execute_sql(source_ddl)

    # --- 3. The Sink (Where the processed data goes) ---
    sink_ddl = """
        CREATE TABLE console_output (
            VendorID DOUBLE,
            trip_distance DOUBLE,
            total_amount DOUBLE
        ) WITH (
            'connector' = 'jdbc',
            'url' = 'jdbc:postgresql://localhost:5432/taxi_db',
            'table-name' = 'taxi_metrices' ,
            'username' = 'root',
            'password' = 'root'
        )
    """
    t_env.execute_sql(sink_ddl)

    # --- 4. The Transformation Logic ---
    print("Starting the Stream Processing Job...")
    t_env.execute_sql("""
        INSERT INTO console_output
        SELECT VendorID, trip_distance, total_amount
        FROM taxi_trips
        WHERE total_amount > 10.0
    """).wait()

if __name__ == '__main__':
    main()