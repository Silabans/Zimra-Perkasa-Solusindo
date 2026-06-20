import os
import csv
import json
from jinja2 import Environment, FileSystemLoader

def generate_seo_pages():
    # 1. Initialize Jinja2 Environment
    env = Environment(loader=FileSystemLoader('.'))
    template = env.get_template('template.html')
    sitemap_template = env.get_template('sitemap_template.xml')
    index_template = env.get_template('index_template.html')
    
    # Create an output directory if it doesn't exist
    output_dir = 'dist'
    os.makedirs(output_dir, exist_ok=True)

    product_list = []
    city_list = []
    product_types = {'powertools': [], 'consumables': [], 'fastenings': []}
    
    # 2. Read the product/region data
    with open('products.csv', mode='r', encoding='utf-8') as csv_file:
        reader = csv.DictReader(csv_file)
        product_list = list(reader)
        
    for row in product_list:
        # Create a clean, SEO-friendly URL slug (e.g., "m16-structural-bolts-manchester.html")
        slug = row['slug']
        filename = f"{slug}.html"
        filepath = os.path.join(output_dir, filename)

        city_list = [city.strip() for city in row['target_regions'].split(',')]
        city_string = ", ".join(city_list)

        schema_areas = [{"@type": "AdministrativeArea", "name": city} for city in city_list]
        schema_json = json.dumps(schema_areas, indent=2)
        
        # Variant logic
        variant_block = ""
        if row.get('variants') and row['variants'].strip():
            variants = [v.strip() for v in row['variants'].split('|')]

            options = ""
            for variant in variants:
                options += f'\n                     <options value="{variant}.lower().replace(" ", "-")" style="margin-bottom: 4px">{variant}</option>'
            
            variant_block = f"""<li class="variant-row">
                    <label for="product-variant"><strong>Available Sizes/Models:</strong></label>
                    <select id="product-variant" name="variant">{options}
                    </select>
                </li>"""

        whatsapp_product = row['product_name'].replace(" ", "%20")
        email_product = row['product_name'].replace(" ", "%20")

        # Render the HTML using the CSV row details
        html_output = template.render(
            product_name=row['product_name'],
            brand=row['brand'],
            category=row['category'],
            city_string=city_string,
            schema_json=schema_json,
            variant_block=variant_block,
            whatsapp_product=whatsapp_product,
            email_product=email_product,
            seller=slug
        )
        
        # Write the file to disk
        with open(filepath, 'w', encoding='utf-8') as out_file:
            out_file.write(html_output)
            
        print(f"Generated: {filename}")

        # Categorizing the products
        product_key = row['category'].lower().replace(' ', '').strip()
        if product_key in product_types:
            product_types[product_key].append((row['product_name'], f"{row['slug']}.html"))

    sitemap_output = sitemap_template.render(products=product_list)
    with open("dist/sitemap.xml", 'w', encoding="utf-8") as out_file:
        out_file.write(sitemap_output)


    index_output = index_template.render(powertools=product_types['powertools'], 
                                         consumables=product_types['consumables'], 
                                         fastenings=product_types['fastenings'])
    
    with open('dist/index.html', 'w', encoding='utf-8') as out_file:
        out_file.write(index_output)

if __name__ == "__main__":
    generate_seo_pages()