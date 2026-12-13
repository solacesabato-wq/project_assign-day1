# Day 1: Customer API Extraction

## Project Overview

This project retrieves customer records from a REST API, inspects the returned JSON structure, extracts important customer fields, flattens nested JSON, and exports the resulting data to a clean CSV file.

The project simulates a data engineering task for Duka Connect, a Nairobi-based B2B distributor, whose analytics team requires a flat customer directory that can be joined with sales data.

The project uses JSONPlaceholder as a mock API for development and testing. It does not contain actual Duka Connect customer records.

## Objectives

- Retrieve JSON data using Python's `requests` library.
- Validate HTTP responses before processing the response body.
- Identify lists, dictionaries, and nested dictionaries in the API response.
- Extract customer IDs, names, emails, cities, and company names.
- Build lists, tuples, and dictionaries using Python.
- Flatten nested JSON into underscore-separated column names.
- Load the flattened records into a pandas DataFrame.
- Convert geographic coordinates into numeric values.
- Export a clean CSV file without a pandas index.
- Handle HTTP, network, timeout, and JSON parsing failures gracefully.

## Project Structure

```text
day1-api-extraction/
├── extract_customers.py
├── requirements.txt
├── README.md
└── output/
    └── customers_clean.csv
```

## Technologies Used

- Python
- Requests
- Pandas
- REST APIs
- JSON
- CSV

## API Source

The project uses the JSONPlaceholder `/users` endpoint.

JSONPlaceholder is a public mock API that returns sample user records. It is used to demonstrate API extraction and transformation without requiring access to the partner's production systems.

The endpoint returns a list of users containing fields such as `id`, `name`, `email`, `address`, and `company`.

## JSON Structure

The top-level API response is a list.

Each user record is a dictionary containing basic fields and nested objects.

Important nested fields include:

- `address`: A dictionary containing street, suite, city, postal code, and geographic information.
- `address.geo`: A nested dictionary containing latitude and longitude.
- `company`: A dictionary containing the company name, catchphrase, and business description.

The `address` and `company` objects are one level below the user record. The `geo` object is two levels below the user record.

The flattening function uses recursion so that nested dictionaries and lists can be processed without hard-coding the field names.

## Transformation Approach

### 1. Extraction

The `fetch_users()` function retrieves the API response using `requests.get()` and a configurable timeout.

The function checks the HTTP status before parsing the response as JSON.

It also validates that the payload is a list containing dictionary records.

### 2. Structure Inspection

The `describe_structure()` function prints the top-level payload type, the type of an individual record, and the types and values of its fields.

This helps identify nested objects before transformation.

### 3. Core Field Extraction

The `extract_core_fields()` function extracts:

- ID
- Name
- Email
- City
- Company name

Missing values for these fields default to an empty string, except for the ID, which defaults to `None`.

If the address or company object is missing or is not a dictionary, the relevant city or company name defaults to an empty string.

### 4. Python Data Structures

The `build_structures()` function demonstrates:

- A list of customer names.
- A list of `(id, email)` tuples.
- A dictionary mapping customer IDs to cities.

The solution uses list comprehensions, a dictionary comprehension, and a regular `for` loop.

### 5. JSON Flattening

The `flatten_user()` function recursively converts nested dictionaries and lists into a flat dictionary.

Nested field names are joined using underscores.

Examples:

- `address.city` becomes `address_city`.
- `address.geo.lat` becomes `address_geo_lat`.
- `address.geo.lng` becomes `address_geo_lng`.

Empty dictionaries and lists are retained as values in the flattened record.

### 6. DataFrame Creation

The `to_dataframe()` function converts flattened records into a pandas DataFrame.

The source field `id` is renamed to `customer_id`.

The column order is:

    "customer_id",
    "name",
    "username",
    "email",
    "phone",
    "website",
    "address_street",
    "address_suite",
    "address_city",
    "address_zipcode",
    "address_geo_lat",
    "address_geo_lng",
    "company_name",
    "company_catchphrase",
    "company_bs"

The latitude and longitude fields are converted to numeric values using `pandas.to_numeric()`.

Invalid coordinate values become missing numeric values rather than causing the conversion to fail.

The function prints the DataFrame shape and data types.

### 7. CSV Export

The `export_csv()` function writes the DataFrame to:

`output/customers_clean.csv`

The function creates the output directory if it does not exist.

The CSV is written using UTF-8 encoding and `index=False`, preventing an unwanted pandas index column from being included.

Running the script again overwrites the existing output file rather than appending duplicate rows.

## Assumptions

- The API returns a list of customer dictionaries.
- Each customer should have a usable identifier.
- Missing names, emails, cities, and company names default to empty strings.
- Missing customer IDs default to `None` during core field extraction.
- Missing or malformed address and company objects are treated as empty dictionaries when extracting core fields.
- Latitude and longitude are expected to contain numeric values or numeric strings.
- Invalid coordinate values are converted to missing numeric values.
- An empty API response is treated as a failed extraction.
- All flattened fields are retained, with the core business fields placed first.
- The source API's customer ID is assumed to be unique; this assumption should be confirmed with the partner before production use.
- The mock API is used for learning and testing, not as a source of actual Duka Connect customer data.

## Installation

Install Python 3 and create a project environment required.

Install the project dependencies:

```bash
python -m pip install -r requirements.txt
```

## How to Run

From the project root directory, execute:

```bash
python extract_customers.py
```

The script retrieves the data, inspects its structure, extracts core fields, demonstrates Python data structures, flattens the JSON, creates a DataFrame, and exports the CSV.

The generated file is:

`output/customers_clean.csv`

The script prints a success message when the extraction and export complete successfully.

If the request or transformation fails, the script prints an error message and exits with a non-zero exit code.

## Failure Testing

The following scenarios should be tested and documented with their actual outcomes.

| Scenario | Test approach | Expected result |
|---|---|---|
| Incorrect URL | Temporarily configure an invalid API endpoint | HTTP error message and non-zero exit |
| Timeout | Configure a delayed endpoint and a shorter request timeout | Timeout message and non-zero exit |
| HTTP 500 | Configure an endpoint that returns HTTP 500 | HTTP status error and non-zero exit |
| Invalid JSON | Configure an endpoint that returns HTML instead of JSON | Invalid JSON message and non-zero exit |

For each test, record whether it passed, the actual error message, and the exit code.

Restore the normal API endpoint after testing and rerun the pipeline to regenerate the successful output.

## Output Validation

After running the pipeline, verify that:

- The CSV exists at the expected path.
- The row count matches the number of records retrieved.
- The customer ID, name, email, city, and company fields are present.
- Nested geographic fields have been flattened.
- Coordinates have numeric data types in the DataFrame.
- The CSV does not contain an unwanted pandas index column.
- Customer IDs are unique when required by the source data contract.
- Rerunning the script replaces the output file.

## Author

Data Engineering Project — Day 1: API Extraction