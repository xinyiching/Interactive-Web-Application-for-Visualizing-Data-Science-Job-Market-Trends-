from flask import render_template
import pandas as pd
import matplotlib.pyplot as plt
import mysql.connector
import mpld3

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

def job_chart_by_location():
    try:
        # Query to get job count per location
        query = "SELECT location, COUNT(*) FROM jobs_updated GROUP BY location ORDER BY COUNT(*) DESC"
        rows = fetch_data_from_db(query)

        # Convert data to Pandas DataFrame
        df = pd.DataFrame(rows, columns=["Location", "Job Count"])

        # Plot Bar Chart
        plt.figure(figsize=(12, 6))
        plt.bar(df["Location"][:10], df["Job Count"][:10], color="skyblue")  # Show top 10 locations
        plt.xticks(rotation=45, ha='right')
        plt.xlabel("Location")
        plt.ylabel("Number of Jobs")
        plt.title("Top 10 Locations with Most Job Vacancies")
        plt.tight_layout()

        # Save plot to an image
        img_path = "static/location_chart.png"
        plt.savefig(img_path)
        plt.close()

        # return render_template("view_charts.html", img_path=img_path)
        return {
            "chart_title": "Top 10 Locations with Most Job Vacancies",
            "chart_path": img_path
        }

    except Exception as e:
        return f"Error: {str(e)}", 500


