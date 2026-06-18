import os
import csv
from jinja2 import Environment, FileSystemLoader

def generate_seo_pages():
    # 1. Initialize Jinja2 Environment
    env = Environment(loader=FileSystemLoader('.'))
    template = env.get_template('template.html')
    sitemap_template = env.get_template('sitemap_template.xml')
    
    # Create an output directory if it doesn't exist
    output_dir = 'dist'
    os.makedirs(output_dir, exist_ok=True)

    product_list = []
    
    # 2. Read the product/location data
    with open('products.csv', mode='r', encoding='utf-8') as csv_file:
        reader = csv.DictReader(csv_file)
        product_list = list(reader)
        
        for row in reader:
            # Create a clean, SEO-friendly URL slug (e.g., "m16-structural-bolts-manchester.html")
            slug = row['target_keyword'].lower().replace(" ", "-")
            filename = f"{slug}.html"
            filepath = os.path.join(output_dir, filename)
            
            # Render the HTML using the CSV row details
            html_output = template.render(
                product_name=row['product_name'],
                brand=row['brand'],
                category=row['category'],
                size=row['size'],
                location=row['location'],
                sku=row['sku'],
                seller=slug
            )
            
            # Write the file to disk
            with open(filepath, 'w', encoding='utf-8') as out_file:
                out_file.write(html_output)
                
            print(f"Generated: {filename}")

    sitemap_output = sitemap_template.render(products=product_list)

    with open("dist/sitemap.xml", 'w', encoding="utf-8") as out_file:
        out_file.write(sitemap_output)



if __name__ == "__main__":
    generate_seo_pages()