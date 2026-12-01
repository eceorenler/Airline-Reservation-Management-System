# Airline Reservation and Flight Management System

COE307 Database Management Systems project.

A MySQL database for managing passengers, airports, aircraft, seats, flights, reservations, payments and tickets, with a Streamlit interface.

## Project structure

```
database/
  01_create_tables.sql   Database and table creation
  02_insert_data.sql     Sample data
  03_structures.sql      Views, stored procedures, stored functions, triggers
  04_transactions.sql    Transaction examples (changes the data)
  05_test_queries.sql    Test queries for all structures
app.py                   Streamlit interface (main page)
pages/                   Other pages of the interface
```

## Database setup

Run the SQL files in MySQL Workbench in this order:

1. `database/01_create_tables.sql`
2. `database/02_insert_data.sql`
3. `database/03_structures.sql`

`05_test_queries.sql` and `04_transactions.sql` are optional.

To reset the database, run `DROP DATABASE airline_reservation_db;` and run the files again.

## Interface setup

1. Install the packages:
   ```
   pip install -r requirements.txt
   ```
2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and write your MySQL password in it.
3. Start the interface:
   ```
   streamlit run app.py
   ```
