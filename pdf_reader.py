import pdfplumber
import re
import json
import os

def extract_pdf_data(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        # Initialize data structure with empty values
        data = {
            "header": {
                "Date": None,
                "Delivery_Note_Number": None,
                "Delegation": None,
                "Route": None,
                "Provider": None,
                "shipping": {
                    "campo_Loja": None
                }
            },
            "lineas": [],
            "validation": {
                "carton_totals": [],
                "total_delivery_match": None
            }
        }

        for page_num, page in enumerate(pdf.pages):
            text = page.extract_text()

            # Extract header from first page only
            if page_num == 0:
                # Extract all header information
                date_match = re.search(r"Date:\s*(\d{2}/\d{2}/\d{4})", text)
                delivery_note_match = re.search(r"Delilvery Note Number:(\d+)", text)
                delegation_match = re.search(r"Physical DC/Indirect", text)
                route_match = re.search(r"Grosse Heide 2", text)
                provider_match = re.search(r" ", text)
                
                # Extract shipping address
                shipping_match = re.search(r"Shipping:.*?( XX)", text, re.DOTALL)
                if shipping_match:
                    data["header"]["shipping"]["campo_Loja"] = shipping_match.group(1).strip()
                
                # Update header fields
                if date_match:
                    data["header"]["Date"] = date_match.group(1)
                if delivery_note_match:
                    data["header"]["Delivery_Note_Number"] = delivery_note_match.group(1).strip()
                
                # Convert None values to empty strings in header
                for key in data["header"]:
                    if key != "shipping":
                        data["header"][key] = data["header"][key] or ""
                data["header"]["shipping"]["campo_Loja"] = data["header"]["shipping"]["campo_Loja"] or ""

            # Process line items
            lines = text.split('\n')
            current_carton = None
            in_product_summary = False
            
            for line in lines:
                # Skip processing if we've reached the Product Summary section
                if "Product Summary" in line:
                    in_product_summary = True
                    continue
                if in_product_summary:
                    continue

                # Extract carton number with flexible pattern
                carton_match = re.match(r'(\d{13})\s+(\d{4})', line)
                if carton_match:
                    current_carton = carton_match.group(1) + carton_match.group(2)
                    continue
                
                # Process product lines
                if current_carton:
                    # Match product line pattern
                    product_match = re.search(
                        r'(\d{20})'  # Product code
                        r'\s*([A-Z0-9-]+(?:-[A-Z0-9]+)*)?'  # Size code
                        r'\s*(.*?)'  # Description
                        r'\s+(\d+)\s*$',  # Quantity
                        line.strip()
                    )
                    
                    if product_match:
                        # Extract fields
                        product_code = product_match.group(1)
                        size = product_match.group(2) or ""
                        description = product_match.group(3).strip()
                        qty = product_match.group(4)
                        
                        # Clean up size code
                        if size:
                            size = size.rstrip('-')
                        
                        # Add to lineas array
                        line_item = {
                            "Carton_Number": current_carton,
                            "Product": product_code,
                            "Size": size,
                            "Description": description,
                            "Qty": qty
                        }
                        data["lineas"].append(line_item)

            # Extract carton totals
            carton_total_match = re.search(r"Carton total\s+(\d+)", text)
            if carton_total_match:
                data["validation"]["carton_totals"].append(carton_total_match.group(1))
            
            # Extract final totals
            total_match = re.search(r"Total cartons\s+(\d+)\s+Total Units\s+(\d+)", text)
            if total_match:
                data["validation"]["total_delivery_match"] = f"{total_match.group(1)}/{total_match.group(2)}"

        # Convert None values to empty strings in validation
        data["validation"]["total_delivery_match"] = data["validation"]["total_delivery_match"] or ""

        return data

def generate_final_json(pdf_path):
    data = extract_pdf_data(pdf_path)
    return data

if __name__ == "__main__":
    pdf_path = r"c:\Users\Gonçalo Fernandes\Desktop\Documentos - Gonçalo\Fichas de trabalho\4º Semestre\Apps STG\PDF_READER_PY [SECOND]\delivery_note.PDF"
    final_data = generate_final_json(pdf_path)
    
    # Save to JSON file
    output_dir = os.path.dirname(pdf_path)
    json_path = os.path.join(output_dir, "delivery_note.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(final_data, f, indent=2, ensure_ascii=False)
    
    # Print the result
    print(json.dumps(final_data, indent=2, ensure_ascii=False))