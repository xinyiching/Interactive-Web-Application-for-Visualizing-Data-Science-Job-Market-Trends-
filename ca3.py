import csv
import mysql.connector
import pandas as pd
import matplotlib

from company_chart import job_chart_by_company
from location_chart import job_chart_by_location
from jobtype_chart import job_chart_by_job_type
from experience_chart import job_chart_by_experience
from salary_chart import salary_distribution_by_location

matplotlib.use('Agg')  # Set the backend to 'Agg' so that plots can be rendered as images
import matplotlib.pyplot as plt
import mpld3
from flask import Flask, jsonify, render_template, request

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

@app.route('/')
def landing_page():
    return render_template('landingpage.html')

@app.route('/templates/current_jobs.html')
def current_jobs():
    try:
        search_query = request.args.get('search','')
        if search_query:
            query = "SELECT * FROM jobs WHERE job_title LIKE %s OR company LIKE %s OR location LIKE %s OR skills_required LIKE %s OR job_type LIKE %s OR experience LIKE %s"
            params = (f"%{search_query}%", f"%{search_query}%", f"%{search_query}%", f"%{search_query}%", f"%{search_query}%", f"%{search_query}%")

        else:   
            query = "SELECT * FROM jobs_updated"
            params = None

        rows = fetch_data_from_db(query, params)

        if not rows:
            return render_template("current_jobs.html", rows=[], message="No data available", total_results=0)

        # Pagination logic
        page = request.args.get('page', default=1, type=int)
        per_page = 50
        total_pages = len(rows) // per_page + (len(rows) % per_page > 0)
        start_idx = (page - 1) * per_page
        end_idx = start_idx + per_page
        paginated_rows = rows[start_idx:end_idx]

        return render_template(
            "current_jobs.html",
            rows=paginated_rows,
            total_pages=total_pages,
            prev_page=max(1, page - 1),
            next_page=min(total_pages, page + 1),
            current_page=page,
            search_query=search_query,
            total_results=len(rows)
        )

    except mysql.connector.Error as err:
        return f"Error: {str(err)}", 500
    except Exception as e:
        print("General error:", e)
        return f"Error: {str(e)}", 500

@app.route('/templates/historical_jobs.html')
def historical_jobs():
    try:
        search_query = request.args.get('search','')
        if search_query:
            query = "SELECT * FROM jobs WHERE job_title LIKE %s OR company LIKE %s OR location LIKE %s OR skills_required LIKE %s OR job_type LIKE %s OR experience LIKE %s"
            params = (f"%{search_query}%", f"%{search_query}%", f"%{search_query}%", f"%{search_query}%", f"%{search_query}%", f"%{search_query}%")
        else:
            query = "SELECT * FROM jobs"
            params = None

        rows = fetch_data_from_db(query, params)

        if not rows:
            return render_template("historical_jobs.html", rows=[], message="No data available", total_results=0 )

        # Pagination logic
        page = request.args.get('page', default=1, type=int)
        per_page = 50
        total_pages = len(rows) // per_page + (len(rows) % per_page > 0)
        start_idx = (page - 1) * per_page
        end_idx = start_idx + per_page
        paginated_rows = rows[start_idx:end_idx]

        return render_template(
            "historical_jobs.html",
            rows=paginated_rows,
            total_pages=total_pages,
            prev_page=max(1, page - 1),
            next_page=min(total_pages, page + 1),
            current_page=page,
            search_query=search_query,
            total_results=len(rows)
        )

    except mysql.connector.Error as err:
        return f"Error: {str(err)}", 500
    except Exception as e:
        print("General error:", e)
        return f"Error: {str(e)}", 500  
        
@app.route('/templates/view_charts.html')
def chart():
    # Get the current chart type from the query parameters (default to 'location')
    chart_type = request.args.get('chart_type', 'location')

    # Generate the chart based on the chart type
    if chart_type == 'location':
        chart_data = job_chart_by_location()
        next_chart = 'company'  
        previous_chart = None   
    elif chart_type == 'company':
        chart_data = job_chart_by_company()
        next_chart = 'job_type'  
        previous_chart = 'location'  
    elif chart_type == 'job_type':
        chart_data = job_chart_by_job_type()
        next_chart = 'experience'  
        previous_chart = 'company'  
    elif chart_type == 'experience':
        chart_data = job_chart_by_experience()
        next_chart = 'salary'  
        previous_chart = 'job_type'
    elif chart_type == 'salary':
        chart_data = salary_distribution_by_location()
        next_chart = 'location'  
        previous_chart = 'experience'
    else:
        return "Invalid chart type", 404

    # Render the template with the chart data
    return render_template(
        "view_charts.html",
        chart_title=chart_data.get("chart_title"),
        chart_path=chart_data.get("chart_path"),
        next_chart=next_chart,
        previous_chart=previous_chart
    )

if __name__ == '__main__':
    app.run(port=5500, debug=True)

