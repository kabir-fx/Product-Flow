import csv
import random
import string

def generate_sku():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

def generate_csv(filename, rows=10000):
    print(f"Generating {rows} rows into {filename}...")
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        # Columns based on spec: SKU, name, description
        writer.writerow(['sku', 'name', 'description'])
        
        for i in range(rows):
            sku = generate_sku()
            name = f"Test Product {sku}"
            description = f"This is a test description for product {sku}. It contains random text to simulate real data."
            writer.writerow([sku, name, description])
            
            if (i + 1) % 50000 == 0:
                print(f"Generated {i + 1} rows...")
    
    print(f"Successfully created {filename}")

if __name__ == "__main__":
    # Generate a file with 500,000 records
    generate_csv("dummy_products_500k.csv", rows=500000)
