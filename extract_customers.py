import sys
from pathlib import Path
import pandas as pd
import requests

# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

API_URL = "https://jsonplaceholder.typicode.com/users"

# The output folder is relative to this Python script.
BASE_DIR = Path(__file__).resolve().parent
OUTPUT_PATH = BASE_DIR / "output" / "customers_clean.csv"

REQUEST_TIMEOUT = 10

# --------------------------------------------------
# 2. Custom exceptions
# --------------------------------------------------

class InvalidJSONResponseError(Exception):
    """Raised when the API response cannot be parsed as JSON."""

class InvalidPayloadError(Exception):
    """Raised when the API returns an unexpected data structure."""

# --------------------------------------------------
# 3. Fetch customer records from the API
# --------------------------------------------------

def fetch_users(url, timeout=10):
    """Fetch users and return the parsed JSON payload."""

    response = requests.get(url, timeout=timeout)

    # Raise an HTTPError for unsuccessful HTTP status codes.
    response.raise_for_status()

    # Parse the response only after checking the HTTP status.
    try:
        payload = response.json()
    except ValueError as exc:
        raise InvalidJSONResponseError(
            "The API returned a response that is not valid JSON."
        ) from exc

    # Validate the top-level structure.
    if not isinstance(payload, list):
        raise InvalidPayloadError(
            "Expected the API to return a list of customer records."
        )

    # Every customer record should be a dictionary.
    if not all(isinstance(user, dict) for user in payload):
        raise InvalidPayloadError(
            "The API returned a list containing a non-dictionary record."
        )

    return payload

# --------------------------------------------------
# 4. Inspect the structure of the API response
# --------------------------------------------------

def describe_structure(payload):
    """Print the types and values of fields in one record."""

    print("Top-level type:", type(payload).__name__)

    if not isinstance(payload, list):
        print("Expected a list of customer records.")
        return

    if not payload:
        print("The API returned an empty list.")
        return

    first_user = payload[0]

    print("One record type:", type(first_user).__name__)

    for key, value in first_user.items():
        print(
            f"Field: {key}, "
            f"Type: {type(value).__name__}, "
            f"Value: {value}"
        )

# --------------------------------------------------
# 5. Extract core customer fields
# --------------------------------------------------

def extract_core_fields(users):
    """Extract ID, name, email, city, and company."""

    customers = []

    for user in users:
        address = user.get("address")
        company = user.get("company")

        # Handle missing or malformed nested objects.
        if not isinstance(address, dict):
            address = {}

        if not isinstance(company, dict):
            company = {}

        customer = {
            "id": user.get("id"),
            "name": user.get("name") or "",
            "email": user.get("email") or "",
            "city": address.get("city") or "",
            "company": company.get("name") or ""
        }

        customers.append(customer)

    return customers

# --------------------------------------------------
# 6. Build lists, tuples, and dictionaries
# --------------------------------------------------

def build_structures(users):
    """Build a list of names, ID/email tuples, and an ID/city dictionary."""

    # List comprehension.
    names = [
        user.get("name") or ""
        for user in users
    ]

    # List comprehension creating tuples.
    id_email_pairs = [
        (user.get("id"), user.get("email") or "")
        for user in users
    ]

    # Dictionary comprehension.
    id_to_city = {
        user["id"]: (
            user.get("address", {}).get("city") or ""
            if isinstance(user.get("address"), dict)
            else ""
        )
        for user in users
        if user.get("id") is not None
    }

    # Plain for loop.
    for name in names:
        print("Customer:", name)

    return names, id_email_pairs, id_to_city

# --------------------------------------------------
# 7. Flatten nested dictionaries and lists
# --------------------------------------------------

def flatten_user(user, parent_key="", sep="_"):
    """
    Flatten nested dictionaries and lists.

    Examples:
        address.city -> address_city
        address.geo.lat -> address_geo_lat
        tags[0] -> tags_0
    """

    if not isinstance(user, dict):
        raise TypeError("Each user record must be a dictionary.")

    flattened = {}

    def flatten_value(value, key):

        if isinstance(value, dict):

            # Preserve empty dictionaries.
            if not value:
                flattened[key] = {}

            for child_key, child_value in value.items():
                new_key = (
                    f"{key}{sep}{child_key}"
                    if key
                    else str(child_key)
                )

                flatten_value(child_value, new_key)

        elif isinstance(value, list):

            # Preserve empty lists.
            if not value:
                flattened[key] = []

            for index, item in enumerate(value):
                new_key = (
                    f"{key}{sep}{index}"
                    if key
                    else str(index)
                )

                flatten_value(item, new_key)

        else:
            flattened[key] = value

    for key, value in user.items():

        new_key = (
            f"{parent_key}{sep}{key}"
            if parent_key
            else str(key)
        )

        flatten_value(value, new_key)

    return flattened

# --------------------------------------------------
# 8. Convert flattened records to a DataFrame
# --------------------------------------------------

def to_dataframe(customers_flat):

    # Convert the flattened JSON records into a DataFrame
    df = pd.DataFrame(customers_flat)

    # Rename id to customer_id and company_catchPhrase to company_catchphrase
    #df.rename(columns={"id": "customer_id"}, inplace=True)
    df.rename(columns={
    "id": "customer_id",
    "company_catchPhrase": "company_catchphrase"
    }, inplace=True)

    # Convert geographical coordinates to numeric values
    df["address_geo_lat"] = pd.to_numeric(
        df["address_geo_lat"], errors="coerce"
    )

    df["address_geo_lng"] = pd.to_numeric(
        df["address_geo_lng"], errors="coerce"
    )

    # Define the required column order
    columns_order = [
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
    ]

    # Reorder columns
    df = df[columns_order]

    return df

# --------------------------------------------------
# 9. Export the DataFrame to CSV
# --------------------------------------------------

def export_csv(df, path):
    """Create the output directory and export the CSV."""

    output_path = Path(path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(
        output_path,
        index=False,
        encoding="utf-8"
    )

    print(f"\nCSV exported successfully: {output_path}")
    print(f"Rows exported: {len(df)}")

# --------------------------------------------------
# 10. Run the complete pipeline
# --------------------------------------------------

def main():

    print("Starting customer API extraction...")

    # Extract.
    users = fetch_users(
        API_URL,
        timeout=REQUEST_TIMEOUT
    )

    print(f"Successfully retrieved {len(users)} records.")

    # Stop if there are no records to export.
    if not users:
        raise InvalidPayloadError(
            "The API returned no customer records."
        )

    # Inspect.
    print("\nInspecting API structure...")
    describe_structure(users)

    # Extract core business fields.
    print("\nExtracting core customer fields...")
    core_customers = extract_core_fields(users)

    print("\nFirst three core records:")
    for customer in core_customers[:3]:
        print(customer)

    # Demonstrate Python data structures.
    print("\nBuilding lists, tuples, and dictionaries...")
    names, id_email_pairs, id_to_city = build_structures(users)

    print("\nNumber of names:", len(names))
    print("Number of ID/email pairs:", len(id_email_pairs))
    print("Number of ID/city mappings:", len(id_to_city))

    # Flatten every record.
    print("\nFlattening customer records...")
    flat_users = [
        flatten_user(user)
        for user in users
    ]

    # Transform into a DataFrame.
    print("\nCreating DataFrame...")
    df = to_dataframe(flat_users)

    # Export.
    export_csv(df, OUTPUT_PATH)

    print("\nCustomer extraction completed successfully.")
# --------------------------------------------------
# 11. Handle failures gracefully
# --------------------------------------------------

if __name__ == "__main__":

    try:
        main()

    except requests.exceptions.Timeout:
        print(
            "ERROR: The API request timed out. "
            "Check the connection or increase the timeout.",
            file=sys.stderr
        )
        sys.exit(1)

    except requests.exceptions.HTTPError as exc:
        status_code = exc.response.status_code if exc.response else "unknown"

        print(
            f"ERROR: The API returned HTTP status {status_code}.",
            file=sys.stderr
        )
        sys.exit(1)

    except requests.exceptions.RequestException as exc:
        print(
            f"ERROR: Could not connect to the API: {exc}",
            file=sys.stderr
        )
        sys.exit(1)

    except InvalidJSONResponseError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)

    except InvalidPayloadError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)

    except (TypeError, ValueError) as exc:
        print(
            f"ERROR: Invalid data encountered during processing: {exc}",
            file=sys.stderr
        )
        sys.exit(1)