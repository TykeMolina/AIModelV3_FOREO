#This code was made exclusively to find errors in the db connection, queries and table structure

import os
import sys

# Add src folder to path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

from src.connect_to_sql import WellnessDatabase


def debug_database():
    print("Debugging database connection...")

    try:
        with WellnessDatabase() as db:
            print(" Database connection successful")

            # Test 1: Simple count query
            print("\n1. Testing simple COUNT query...")
            try:
                result = db.fetch_query("SELECT COUNT(*) as total_records FROM factwellbeing")
                print(f"   Raw result: {result}")
                if result and isinstance(result, list) and len(result) > 0:
                    print(f"    Total records: {result[0][0]}")
                else:
                    print("    No data returned")
            except Exception as e:
                print(f"     COUNT query failed: {e}")

            # Test 2: Check table structure
            print("\n2. Testing table structure...")
            try:
                result = db.fetch_query("SELECT * FROM factwellbeing LIMIT 1")
                print(f"   Raw result: {result}")
                if result and isinstance(result, list) and len(result) > 0:
                    print(f"    Table has data, first row: {len(result[0])} columns")
                    # Show column names by checking information_schema
                    col_result = db.execute_query("""
                        SELECT column_name, data_type 
                        FROM information_schema.columns 
                        WHERE table_name = 'factwellbeing' 
                        ORDER BY ordinal_position
                    """)
                    if col_result:
                        print("     Table columns:")
                        for col in col_result[:5]:  # Show first 5 columns
                            print(f"     - {col[0]} ({col[1]})")
                else:
                    print("     No data in table")
            except Exception as e:
                print(f"    Structure query failed: {e}")

            # Test 3: Test specific wellness query
            print("\n3. Testing wellness query...")
            try:
                result = db.fetch_query("""
                    SELECT 
                        energy_lvl,
                        sleep_hours,
                        steps,
                        stress_lvl
                    FROM factwellbeing 
                    LIMIT 3
                """)
                print(f"   Raw result: {result}")
                if result:
                    print(f"    Sample data retrieved: {len(result)} rows")
                    for i, row in enumerate(result):
                        print(f"     Row {i + 1}: Energy={row[0]}, Sleep={row[1]}, Steps={row[2]}, Stress={row[3]}")
                else:
                    print("    No wellness data returned")
            except Exception as e:
                print(f"    Wellness query failed: {e}")

    except Exception as e:
        print(f" Database connection failed: {e}")


if __name__ == "__main__":
    debug_database()