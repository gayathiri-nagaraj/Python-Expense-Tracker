
# Python Expense Tracker

## Project Description
A web-based financial management application
built using Python and Flask.

Users can track income, expenses, calculate
balances and analyze monthly spending.

## Technologies Used
- Python
- Flask
- SQLite
- Pandas
- Plotly
- HTML
- CSS
- JavaScript

## Features
- Add income and expenses
- Edit transactions
- Delete transactions
- Calculate total income
- Calculate total expenses
- Available balance calculation
- Monthly expense analytics
- SQLite database integration
- Application logging
- Exception handling

## Project Structure

Python-Expense-Tracker/
- app.py
- database.py
- requirements.txt
- README.md
- models/
  - analytics.py
- templates/
  - index.html
  - edit.html
- static/
  - style.css
  - script.js
- logs/

## Installation

1. Clone the repository.
2. Create a virtual environment.
3. Install dependencies.

```bash
pip install -r requirements.txt
```

4. Run the application.

```bash
python app.py
```

5. Open http://127.0.0.1:5000

## Database Schema

Table: expenses

- id
- title
- amount
- category
- date
- description
- transaction_type

## Future Improvements
- User authentication
- Downloadable expense reports
- Budget alerts
- Advanced financial analytics
