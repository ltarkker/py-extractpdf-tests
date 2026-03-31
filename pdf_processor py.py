import pdfplumber
import re
import json
import os

def extract_pdf_data(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        data = {
            "header": {
                "Date": "",
                "Delivery_Note_Number": "",
                "Order": "",
                "Order_Customer": "",
                "Customer": "",
                "shipping": {
                    "campo_Loja": ""
                }
            },
            "lineas": [],
            "validation": {
                "carton_totals": [],
                "total_delivery_match": ""
            }
        }

        for page_num, page in enumerate(pdf.pages):
            text = page.extract_text()

            # Extract header from first page only
            if page_num == 0:
                date_match = re.search(r"Fecha:\s*(\d{2}/\d{2}/\d{4})", text)
                delivery_note_match = re.search(r"Liquidación:\s*(\d+)(?=\s|$)", text)
                delegation_match = re.search(r"Delegación:\s*([\d\s\-\w]+)(?=\s+Ruta:)", text)
                route_match = re.search(r"Ruta:\s*([\d\w]+\s*-\s*RUTA\s*BENIDORM)", text)
                provider_match = re.search(r"Proveedor:\s*([\d\s\-\w.,]+)(?=\s+Liquidación:)", text)

                data["header"] = {
                    "Date": date_match.group(1) if date_match else "",
                    "Delivery_Note_Number": delivery_note_match.group(1) if delivery_note_match else "",
                    "Delegation": delegation_match.group(1).strip() if delegation_match else "",
                    "Route": route_match.group(1).strip() if route_match else "",
                    "Provider": provider_match.group(1).strip() if provider_match else "",
                    "shipping": {
                        "campo_Loja": ""
                    }
                }

            # Extract tables - focusing on the content between headers
            tables = page.extract_tables()
            
            for table in tables:
                if not table or len(table) < 2:
                    continue
                
                # Process each row
                for row in table:
                    if len(row) >= 5:  # We expect at least 5 columns
                        # Skip header or empty rows
                        if not any(row) or any(header in str(row[0]).upper() for header in ['CONCEPTO', 'TIPO DE CONCEPTO']):
                            continue
                            
                        # Clean and process the row
                        concepto = str(row[0]).strip() if row[0] else ""
                        familia = str(row[1]).strip() if row[1] else ""
                        cantidad = str(row[2]).strip() if row[2] else "0"
                        imp_unitario = str(row[3]).strip() if row[3] else "0"
                        importe = str(row[4]).strip() if row[4] else "0"
                        
                        # Skip empty rows
                        if not concepto:
                            continue
                            
                        # Convert numeric values and handle comma decimal separator
                        try:
                            cantidad = float(cantidad.replace(',', '.'))
                            imp_unitario = float(imp_unitario.replace(',', '.'))
                            importe = float(importe.replace(',', '.'))
                        except ValueError:
                            continue
                            
                        data["lineas"].append({
                            "Carton_Number": "",  # Maintained for structure
                            "Product": concepto,
                            "Size": familia,
                            "Qty": str(cantidad),
                            "Imp_Unitario": str(imp_unitario),
                            "Importe": str(importe)
                        })

            # Extract totals - using more precise patterns
            importe_fijos_pattern = r"Importe Fijos:\s*([\d,.]+)"
            importe_variables_pattern = r"Importe Variables:\s*([\d,.]+)"
            importe_total_pattern = r"IMPORTE TOTAL:\s*([\d,.]+)"
            
            totals = []
            
            # Find all matches to get the last occurrence
            fijos_matches = list(re.finditer(importe_fijos_pattern, text))
            variables_matches = list(re.finditer(importe_variables_pattern, text))
            total_matches = list(re.finditer(importe_total_pattern, text))
            
            if fijos_matches:
                fijos_total = float(fijos_matches[-1].group(1).replace(',', '.'))
                totals.append(f"Importe Fijos: {fijos_total:.3f}")
            
            if variables_matches:
                variables_total = float(variables_matches[-1].group(1).replace(',', '.'))
                totals.append(f"Importe Variables: {variables_total:.3f}")
            
            if total_matches:
                total = float(total_matches[-1].group(1).replace(',', '.'))
                totals.append(f"Importe Total: {total:.2f}")
            
            data["validation"]["total_delivery_match"] = ", ".join(totals)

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