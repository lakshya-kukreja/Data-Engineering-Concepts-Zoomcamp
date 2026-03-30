from mcp.server.fastmcp import FastMCP
import duckdb

# 1. Initialize the Server
mcp = FastMCP("Taxi Data Server")

# 2. Define a Tool using a simple decorator
@mcp.tool()
def get_daily_revenue(trip_date: str) -> str:
    """
    Get the total taxi revenue for a specific date.
    Format date as YYYY-MM-DD.
    """
    try:
        # Connect to the DuckDB database 
        conn = duckdb.connect('local-taxi-data.duckdb', read_only=True)
        
        # Query the data
        query = f"""
            SELECT total_revenue 
            FROM reports.daily_revenue 
            WHERE trip_date = '{trip_date}'
        """
        result = conn.execute(query).fetchone()
        
        if result:
            return f"The total revenue for {trip_date} was ${result[0]}"
        return f"No revenue data found for {trip_date}."
        
    except Exception as e:
        return f"Database error: {str(e)}"

# 3. Run the Server
if __name__ == "__main__":
    mcp.run(transport="stdio")