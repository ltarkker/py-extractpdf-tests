import pdfplumber
import re
import json
from collections import defaultdict

def extract_pdf_data(pdf_path):
    with pdfplumber.open(pdf_path) as pdf:
        data = {
            "header": {},
            "line_items": [],
            "carton_totals": {},
            "total_delivery": ""
        }

        for page in pdf.pages:
            text = page.extract_text()

            # Extrair header (exemplo ajustado)
            if page.page_number == 0:
                data["header"] = {
                    "Date": re.search(r"Date:\s*(\d{2}/\d{2}/\d{4})", text).group(1),
                    "Delivery_Note_Number": re.search(r"Delivery Note Number:\s*(\d+)", text, re.IGNORECASE).group(1),
                    "Order": re.search(r"+Order\s+(\d+)", text, re.IGNORECASE).group(1) if re.search(r"s+Order", text) else "Não encontrado",
                    "Order_Customer": re.search(r"Order\s+Customer\s+(\d+)", text, re.IGNORECASE).group(1) if re.search(r"Order\s+Customer", text) else "Não encontrado",
                    "Customer": re.search(r"Customer:\s*(.*?)(?=\nShipping)", text, re.DOTALL).group(1).strip(),
                    "shipping": {
                        "campo_Loja": re.search(r"Shipping:\s*(.*?)\n\d{4}-\d{3}", text, re.DOTALL).group(1).strip()
                    }
                }

            # Extrair carton totals
            carton_matches = re.findall(r"Carton\s*Total\s*:\s*(\d+)\s*\(Carton\s*Number\s*:\s*([\d\s]+)\)", text, re.IGNORECASE)
            for total, carton in carton_matches:
                data["carton_totals"][carton.strip()] = total


            # Extrair tabelas
            table_settings = {
                "vertical_strategy": "lines",
                "horizontal_strategy": "lines",
                "snap_tolerance": 10,
                "join_tolerance": 10
            }
            tables = page.extract_tables(table_settings)

            
            if tables:
                for table in tables:
                    if len(table) > 0:
                        headers = [cell.strip().lower() if cell else "" for cell in table[0]]
                        if "carton number" in headers and "product" in headers:
                            for row in table[1:]:
                                if len(row) >= 7:
                                    carton = row[0] if row[0] else last_carton
                                    last_carton = carton

                                    data["line_items"].append({
                                        "Carton_Number": row[0],
                                        "Order": row[1],
                                        "Product": row[3],
                                        "Size": row[4],
                                        "Qty": row[6]  # Índice corrigido
                                    })


            # Extrair Total Delivery (última página)
            total_match = re.search(r"Total\s+Delivery\s+(\d+)", text, re.IGNORECASE)
            if total_match:
                data["total_delivery"] = total_match.group(1)

      


            #Extract only the header from the first page
            if page.page_number == 1:
                # Extrair todos os campos com verificações condicionais
                #date_match = re.search(r"Date:\s*(\d{2}/\d{2}/\d{4})", text, re.IGNORECASE)
                #delivery_note_match = re.search(r"Delivery\s+Note\s+Number:\s*(\d+)", text, re.IGNORECASE)
                ##order_match = re.search(r"\s+Order\s*(\d+)", text, re.IGNORECASE)
                levi_order_match = re.search(r"Levi\s+Order\s*(No:)?\s*(\d+)", text, re.IGNORECASE)
                if levi_order_match:
                    data["header"]["Order"] = levi_order_match.group(2)
                else:
                    data["header"]["Order"] = "Não encontrado"

                order_customer_match = re.search(r"Order\s+Customer\s*(\d+)", text, re.IGNORECASE)
                #customer_match = re.search(r"Name:\s*(.*?)(?=\n)", text, re.IGNORECASE)
                #shipping_match = re.search(r"Shipping:\s*(LOJA\s+\w+)", text, re.IGNORECASE)

                date_match = re.search(r"Date:\s*(\d{2}/\d{2}/\d{4})", text)
                delivery_note_match = re.search(r"Delilvery\s+Note\s+Number:\s*(\d+)", text, re.IGNORECASE)
                customer_match = re.search(r"Name:\s*(.*?)(?=\nShipping)", text, re.DOTALL)
                shipping_match = re.search(r"Shipping:\s*(.*?)(?=\n\d)", text, re.DOTALL)
                total_match = re.search(r"Total\s+Delivery\s+(\d+)", text, re.IGNORECASE)




            # Preencher o header com verificações
            data["header"] = {
                "Date": date_match.group(1) if date_match else "Não encontrado",
                "Delivery_Note_Number": delivery_note_match.group(1) if delivery_note_match else "Não encontrado",
                "Order": levi_order_match.group(1) if levi_order_match else "Não encontrado",
                "Order_Customer": order_customer_match.group(1) if order_customer_match else "Não encontrado",
                "Customer": customer_match.group(1).strip() if customer_match else "Não encontrado",
                "shipping": {
                "campo_Loja": shipping_match.group(1) if shipping_match else "Não encontrado"
                }
            }
            
            #Extract itens from tables
            for table in tables:
                headers = [cell.strip().lower() if cell else "" for cell in table[0]]
            
                if "carton number" in headers and "product" in headers:
                    for row in table[1: ]:
                        if len(row) >=5:
                            data["line_items"].append({
                                "Carton_Number": f"{row[0]} {row[1]}", #Combines code and suffix

                                "Product": row[2],
                                "Size": row[3],
                                "Qty": row[4]
                            })
        
            #Extract carton totals
            carton_matches = re.findall(r"Carton total\s+(\d+)\s+\(Carton Number:\s*([\d\s]+)\)", text)

            for total, carton in carton_matches:
                data["carton_totals"][carton.strip()] = total

                #Extract total delivery
                if not data["total_delivery"]:
                    total_match = re.search(r"Total Delivery\s+(\d+)", text)
                    if total_match:
                        data["total_delivery"] = total_match.group(1)

        return data
    


def generate_final_json(pdf_path):
    raw_data = extract_pdf_data(pdf_path)
    
    output = {
        "header": raw_data["header"],
        "lineas": raw_data["line_items"],
        "validation": {
            "carton_totals": [],
            "total_delivery_match": ""
        }
    }

    # Calcular soma das quantidades (Qty)
    qty_sums = defaultdict(int)
    total_qty = 0
    for item in raw_data["line_items"]:
        qty = int(item["Qty"]) if item.get("Qty") else 0
        qty_sums[item["Carton_Number"]] += qty
        total_qty += qty

    # Validar cartons
    for carton, pdf_total in raw_data["carton_totals"].items():
        json_sum = qty_sums.get(carton, 0)
        output["validation"]["carton_totals"].append({
            "Carton_Number": carton,
            "PDF_Carton_Total": pdf_total,
            "JSON_Qty_Total": json_sum,
            "Status": "Match" if str(json_sum) == pdf_total else f"Mismatch: PDF {pdf_total} vs JSON {json_sum}"
        })

    # Validar total delivery
    try:
        pdf_total = int(raw_data["total_delivery"]) if raw_data["total_delivery"] else 0
    except ValueError:
        pdf_total = 0

    output["validation"]["total_delivery_match"] = (
        "Match" if total_qty == pdf_total else f"Mismatch: PDF {pdf_total} vs JSON {total_qty}"
    )

    return output



    #Calculate total quantity to validation
    #qty_sums = defaultdict(int)
    #total_qty = 0

    #for item in raw_data["line_items"]:
        #carton = item["Carton_Number"]
        #qty = int(item["Qty"])
        #qty_sums[carton] += qty
        #total_qty += qty

    #Validate cartons
    #for carton, pdf_total in raw_data["carton_totals"].items():
        #json_sum = qty_sums.get(carton, 0)

        #output["validation"]["carton_totals"].append({
        #"Carton_Number": carton,
        #"PDF_Carton_Total": pdf_total,
        #"JSON_Qty_Total": json_sum,
        #"Status": "Match" if str(json_sum) == pdf_total else
        #f"Mismatch: PDF {pdf_total} vs JSON {json_sum}"
        #})

    #Validate total
    #pdf_total = int(raw_data["total_delivery"])
    #output["validation"]["total_delivery_match"] = (
        #"Match" if total_qty == pdf_total else
        #f"Mismatch: PDF {pdf_total} vs JSON {total_qty}"
    #)
    
    #return output

#Use #####
if __name__ == "__main__":
    pdf_path = r"c:\Users\Gonçalo Fernandes\Desktop\Documentos - Gonçalo\Fichas de trabalho\4º Semestre\Apps STG\PDF_READER_PY [SECOND]\delivery_note.PDF"
    final_data = generate_final_json(pdf_path)

    # Salvar em JSON (caminho com permissão)
    output_path = r"C:\Users\Gonçalo Fernandes\Desktop\output.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(final_data, f, indent=2, ensure_ascii=False)

    print(json.dumps(final_data, indent=2, ensure_ascii=False))