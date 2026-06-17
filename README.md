# SQLite Sales Analysis

This project analyzes sales data stored in an SQLite database using Python and Pandas.

The script reproduces a complex SQL analytics query using Python operations.

## Features

- Monthly revenue per city
- Number of orders per city
- Active customers count
- Average order value
- Revenue growth vs previous month
- Ranking cities by monthly revenue
- Revenue category classification

## Technologies

- Python
- SQLite
- Pandas
- NumPy

## How to Run

Install dependencies:

pip install -r requirements.txt

Run the script:

python main.py

## Database Structure

The database should contain two tables:

customers  
orders

orders must include:

order_id  
customer_id  
order_date  
total_amount  
status

customers must include:

customer_id  
city
