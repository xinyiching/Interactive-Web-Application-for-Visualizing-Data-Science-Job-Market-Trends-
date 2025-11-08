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

def job_chart_by_experience():
    try:
        # Query to get job count per job type
        query = "SELECT experience, COUNT(*) FROM jobs_updated WHERE experience IN ('Entry Level', 'Mid Level', 'Senior Level', 'Other') GROUP BY experience LIMIT 4"
        rows = fetch_data_from_db(query)

        # Convert data to Pandas DataFrame  
        df = pd.DataFrame(rows, columns=["Experience", "Job Count"])

        # Plot Pie Chart
        plt.figure(figsize=(6,6))
        plt.pie(df["Job Count"], labels=df["Experience"], autopct="%.1f%%", startangle=140, colors=["#F4D03F", "#F8AE54", "#EC7063","#52BE80"])
        plt.title("Distribution of Experience")
        plt.tight_layout()

        # Save plot to an image
        img_path = "static/experience_chart.png"  
        plt.savefig(img_path)
        plt.close()

        # Return the chart details
        return {
            "chart_title": "Distribution of Experience",
            "chart_path": img_path
        }

    except Exception as e:
        return f"Error: {str(e)}", 500

