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

def job_chart_by_job_type():
    try:
        # Query to get job count per job type
        query = "SELECT job_type, COUNT(*) FROM jobs_updated WHERE job_type IN ('Full-Time', 'Part-Time', 'Contract', 'Internship', 'Permanent') GROUP BY job_type LIMIT 5"
        rows = fetch_data_from_db(query)

        # Convert data to Pandas DataFrame  
        df = pd.DataFrame(rows, columns=["Job Type", "Job Count"])

        # Plot Pie Chart
        plt.figure(figsize=(6, 6))
        plt.pie(df["Job Count"], labels=df["Job Type"], autopct="%.1f%%", startangle=140, colors=["#92C5F9","#B6A6E9","#AFDC8F","#F8AE54","#D76C82"])
        plt.title("Distribution of Job Types")
        plt.tight_layout()

        # Save plot to an image
        img_path = "static/job_type_chart.png"  
        plt.savefig(img_path)
        plt.close()

        # Return the chart details
        return {
            "chart_title": "Distribution of Job Types",
            "chart_path": img_path
        }

    except Exception as e:
        return f"Error: {str(e)}", 500

