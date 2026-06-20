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
    
    output_dir = 'dist'
    os.makedirs(output_dir, exist_ok=True)

    product_list = []
    
    # 2. Read product dataset
    with open('products.csv', mode='r', encoding='utf-8') as csv_file:
        reader = csv.DictReader(csv_file)
        product_list = list(reader)
        
    # Dict to group products by category dynamically: {"Category Name": [{"name": "...", "url": "..."}, ...]}
    categorized_products = {}
        
    for row in product_list:
        slug = row['slug']
        filename = f"{slug}.html"
        filepath = os.path.join(output_dir, filename)

        city_list = [city.strip() for city in row['target_regions'].split(',')]
        city_string = ", ".join(city_list)

        schema_areas = [{"@type": "AdministrativeArea", "name": city} for city in city_list]
        schema_json = json.dumps(schema_areas, indent=2)
        
        # Fixed variant dropdown markup generation logic
        variant_block = ""
        if row.get('variants') and row['variants'].strip():
            variants = [v.strip() for v in row['variants'].split('|')]
            options = ""
            for variant in variants:
                v_value = variant.lower().replace(" ", "-")
                options += f'\n                    <option value="{v_value}">{variant}</option>'
            
            variant_block = f"""<li class="variant-row">
                    <label for="product-variant"><strong>Available Sizes/Models:</strong></label>
                    <select id="product-variant" name="variant">{options}
                    </select>
                </li>"""

        whatsapp_product = row['product_name'].replace(" ", "%20")
        email_product = row['product_name'].replace(" ", "%20")

        # Render explicit parameters using the Jinja template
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
        
        with open(filepath, 'w', encoding='utf-8') as out_file:
            out_file.write(html_output)
            
        print(f"Generated: {filename}")

        # Populate categories map dynamically to accommodate all industrial lines
        category_name = row['category'].strip()
        if category_name not in categorized_products:
            categorized_products[category_name] = []
            
        categorized_products[category_name].append({
            'name': f"{row['brand']} {row['product_name']}",
            'url': filename
        })

    # Render structural XML Sitemap file
    sitemap_output = sitemap_template.render(products=product_list)
    with open("dist/sitemap.xml", 'w', encoding="utf-8") as out_file:
        out_file.write(sitemap_output)

    # Render Master Index directory mapping the dynamic dictionary collections
    index_output = index_template.render(categorized_products=categorized_products)
    with open('dist/index.html', 'w', encoding='utf-8') as out_file:
        out_file.write(index_output)
        
    print("🚀 Standalone deployment build completed successfully within /dist")

if __name__ == "__main__":
    generate_seo_pages()