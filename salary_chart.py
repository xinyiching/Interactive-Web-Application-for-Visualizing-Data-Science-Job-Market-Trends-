from flask import Flask, render_template, abort
import pandas as pd
import matplotlib.pyplot as plt
import mysql.connector
from decimal import Decimal

app = Flask(__name__)

# Database connection settings
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'ds_jobs'
}

# Function to fetch data from MySQL
def fetch_data_from_db(query, params=None):
    print("Connecting to database...")
    connection = mysql.connector.connect(**db_config)
    cursor = connection.cursor()
    print("Executing query...")
    cursor.execute(query, params or ())
    data = cursor.fetchall()
    cursor.close()
    connection.close()
    return data

def salary_distribution_by_location():
    try:
        # Get the top 5 locations based on job count
        top_locations_query = """
            SELECT location, COUNT(*) as job_count 
            FROM jobs_updated 
            GROUP BY location 
            ORDER BY job_count DESC 
            LIMIT 5
        """
        top_locations = fetch_data_from_db(top_locations_query)

        # Extract location names from the fetched data
        top_location_names = [loc[0] for loc in top_locations]

        # Fetch salary data for the top 5 locations
        placeholders = ", ".join(["%s"] * len(top_location_names))
        salary_query = f"""
            SELECT location, salary 
            FROM jobs_updated 
            WHERE location IN ({placeholders})
        """

        # Execute the query with the location names as parameters
        salary_data = fetch_data_from_db(salary_query, tuple(top_location_names))

        # Convert data to Pandas DataFrame
        df = pd.DataFrame(salary_data, columns=["Location", "Salary"])

        # Step 3: Convert Decimal salaries to float
        df["Salary"] = df["Salary"].apply(lambda x: float(x) if isinstance(x, Decimal) else x)

        # Step 4: Plot Boxplot
        plt.figure(figsize=(10,6))
        df.boxplot(column="Salary", by="Location", grid=False, patch_artist=True, 
                   boxprops=dict(facecolor="#92C5F9"), medianprops=dict(color="red"))
        plt.title("Salary Distribution Across Top 5 Locations")
        plt.suptitle("")  # Remove default subtitle
        plt.xlabel("Location")
        plt.ylabel("Salary")
        plt.xticks(rotation=45)  
        plt.tight_layout()

        # Save plot to an image
        img_path = "static/salary_chart.png"
        plt.savefig(img_path)
        plt.close()

        # Return the chart details as a dictionary
        return {
            "chart_title": "Salary Distribution Across Top 5 Locations",
            "chart_path": img_path
        }

    except Exception as e:
        print("Error occurred:", str(e))  
        abort(500, description=str(e))  

