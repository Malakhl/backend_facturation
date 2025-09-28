import re
import fitz  # PyMuPDF
import os
import tempfile
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # ✅ autorise toutes les origines par défaut

# ------------------ Extraction des données ------------------
# def extract_invoice_lines_agence(text):
#     results = []

#     # N° facture (première ligne ex: 598/2182211 -> 5982182211)
#     facture_match = re.search(r'^(\d+/\d+)', text, re.MULTILINE)
#     facture_id = facture_match.group(1).replace("/", "") if facture_match else None

#     # Extraire la section après "Taxe"
#     taxe_sections = text.split("Taxe")
#     if len(taxe_sections) < 2:
#         return results  # rien trouvé

#     section = taxe_sections[1]

#     # Trouver tous les blocs "Fret"
#     fret_blocks = re.split(r'\bFret\b', section)
#     for block in fret_blocks[1:]:  # ignorer ce qui est avant le premier "Fret"
#         line_data = {
#             "facture_id": facture_id,
#             "date": None,
#             "remorque": None,
#             "tracteur": None,
#             "montant_ht": None,
#             "dist": "null",
#             "prestation": None
#         }

#         # Date (dd.mm.yyyy)
#         date_match = re.search(r'(\d{2}\.\d{2}\.\d{4})', block)
#         if date_match:
#             line_data["date"] = date_match.group(1)

#         # Montant HT (ex: 444,81)
#         montant_match = re.search(r'(\d{1,3}(?:\.\d{3})*,\d{2})', block)
#         if montant_match:
#             line_data["montant_ht"] = montant_match.group(1)

#         # Remorque
#         remorque_match = re.search(r'Remorque\s+([A-Z0-9]+)', block)
#         if remorque_match:
#             line_data["remorque"] = remorque_match.group(1)
#         else:
#             generic_remorque = re.search(r'\b([A-Z]{2}\d{3,4}[A-Z]{0,3}|\d{2}[A-Z]{2}\d+)\b', block)
#             if generic_remorque:
#                 line_data["remorque"] = generic_remorque.group(1)

#         # Tracteur
#         tracteur_match = re.search(r'\+([A-Z0-9]+)', block)
#         if tracteur_match:
#             line_data["tracteur"] = tracteur_match.group(1)
#         else:
#             tracteur_match2 = re.search(r'tracteur\s*([A-Z0-9]+)', block, re.IGNORECASE)
#             if tracteur_match2:
#                 line_data["tracteur"] = tracteur_match2.group(1)

#         # Distance
#         dist_match = re.search(r'(Yalova\s*/\s*Sete|Sete\s*/\s*Yalova)', block, re.IGNORECASE)
#         if dist_match:
#             line_data["dist"] = dist_match.group(1)

#         # Prestation
#         prestation_match = re.search(r'A\s+(.*?)\s*Compte réfléchi', block, re.DOTALL)
#         if prestation_match:
#             line_data["prestation"] = " ".join(prestation_match.group(1).split())

#         results.append(line_data)

#     return results

# # ------------------ Traitement des PDF ------------------
# def process_pdfs_from_files_agence(files):
#     all_lines = []

#     for file in files:
#         # Sauvegarder fichier temporaire
#         with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
#             file.save(tmp.name)
#             tmp_path = tmp.name

#         # Lire PDF avec PyMuPDF
#         doc = fitz.open(tmp_path)
#         text = ""
#         for page in doc:
#             text += page.get_text() + "\n"
#         doc.close()  

#         # Extraire les informations
#         invoice_lines = extract_invoice_lines_agence(text)
#         all_lines.extend(invoice_lines)

#         print(f"✅ Traité {file.filename} -> {invoice_lines}")

#         os.remove(tmp_path)  

#     return all_lines


def extract_invoice_lines_agence_from_page(text):
    results = []

    # N° facture (première ligne ex: 598/2182211 -> 5982182211)
    facture_match = re.search(r'^(\d+/\d+)', text, re.MULTILINE)
    facture_id = facture_match.group(1).replace("/", "") if facture_match else None

    # Extraire la section après "Taxe"
    taxe_sections = text.split("Taxe")
    if len(taxe_sections) < 2:
        return results  # rien trouvé

    section = taxe_sections[1]

    # Trouver tous les blocs "Fret"
    fret_blocks = re.split(r'\bFret\b', section)
    for block in fret_blocks[1:]:  # ignorer ce qui est avant le premier "Fret"
        line_data = {
            "facture_id": facture_id,
            "date": None,
            "remorque": None,
            "tracteur": None,
            "montant_ht": None,
            "dist": "null",
            "prestation": None
        }

        # Date (dd.mm.yyyy)
        date_match = re.search(r'(\d{2}\.\d{2}\.\d{4})', block)
        if date_match:
            line_data["date"] = date_match.group(1)

        # Montant HT (ex: 444,81)
        montant_match = re.search(r'(\d{1,3}(?:\.\d{3})*,\d{2})', block)
        if montant_match:
            line_data["montant_ht"] = montant_match.group(1)

        # Remorque
        remorque_match = re.search(r'Remorque\s+([A-Z0-9]+)', block)
        if remorque_match:
            line_data["remorque"] = remorque_match.group(1)
        else:
            generic_remorque = re.search(r'\b([A-Z]{2}\d{3,4}[A-Z]{0,3}|\d{2}[A-Z]{2}\d+)\b', block)
            if generic_remorque:
                line_data["remorque"] = generic_remorque.group(1)

        # Tracteur
        tracteur_match = re.search(r'\+([A-Z0-9]+)', block)
        if tracteur_match:
            line_data["tracteur"] = tracteur_match.group(1)
        else:
            tracteur_match2 = re.search(r'tracteur\s*([A-Z0-9]+)', block, re.IGNORECASE)
            if tracteur_match2:
                line_data["tracteur"] = tracteur_match2.group(1)

        # Distance
        dist_match = re.search(r'(Yalova\s*/\s*Sete|Sete\s*/\s*Yalova)', block, re.IGNORECASE)
        if dist_match:
            line_data["dist"] = dist_match.group(1)

        # Prestation
        prestation_match = re.search(r'A\s+(.*?)\s*Compte réfléchi', block, re.DOTALL)
        if prestation_match:
            line_data["prestation"] = " ".join(prestation_match.group(1).split())

        results.append(line_data)

    return results

# ------------------ Traitement des PDFs page par page ------------------
def process_pdfs_from_files_agence(files):
    all_lines = []

    for file in files:
        # Sauvegarder fichier temporaire
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            file.save(tmp.name)
            tmp_path = tmp.name

        # Lire PDF avec PyMuPDF
        doc = fitz.open(tmp_path)
        
        # Traiter chaque page séparément
        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text()
            
            # Vérifier si cette page contient des données de facture agence
            if any(keyword in text for keyword in ["Taxe", "Fret", "Remorque", "Yalova", "Sete"]):
                invoice_lines = extract_invoice_lines_agence_from_page(text)
                all_lines.extend(invoice_lines)
        
        doc.close()  

        print(f"✅ Traité {file.filename} -> {len(invoice_lines)} lignes trouvées")

        os.remove(tmp_path)  

    return all_lines





#################partie facture Aml #########################
# ------------------ Extraction des données ------------------
# def extract_invoice_data_Aml(text):
#     data = {
#         "N_CL_Transp":"47311645",
#         "N_DOC_Externe": None,
#         "Remorque": [],
#         "date": None,
#         "total": None
#     }

#     lines = text.strip().split('\n')

#     # Facture ID
#     for i, line in enumerate(lines):
#         if line.strip() == "Facture" and i + 1 < len(lines):
#             data["N_DOC_Externe"] = lines[i + 1].strip()
#             break

#     # Date uniquement (JJ/MM/AA)
#     date_pattern = r'(\d{2}/\d{2}/\d{2})'
#     for line in lines:
#         match = re.search(date_pattern, line)
#         if match:
#             data["date"] = match.group(1)
#             break

#     # Remorque
#     in_merchandise_section = False
#     for line in lines:
#         line_clean = line.strip()
#         if not line_clean:
#             continue
#         if any(keyword in line_clean.upper() for keyword in ['REMOLQUE', 'TANGER', 'ALGECIRAS']):
#             in_merchandise_section = True
#             continue
#         if re.search(r'FRET|BOS|FUEL|SURCHARGE|EMISSIONS|T-3', line_clean):
#             in_merchandise_section = False
#             continue
#         if in_merchandise_section:
#             vehicle_codes = re.findall(r'\b[A-Z]{2}\d{2,3}[A-Z]{2,3}\b', line_clean)
#             for code in vehicle_codes:
#                 if code not in data["Remorque"]:
#                     data["Remorque"].append(code)

#     # Total
#     numeric_pattern = r'(\d{1,3}(?:\.\d{3})*,\d{2})'
#     numeric_values = re.findall(numeric_pattern, text)
#     if numeric_values:
#         data["total"] = numeric_values[-1]

#     return data

# # ------------------ Traitement des PDF ------------------
# def process_pdfs_from_files_aml(files):
#     all_data = {}

#     for file in files:
#         # Sauvegarder fichier temporaire
#         with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
#             file.save(tmp.name)
#             tmp_path = tmp.name

#         # Lire PDF avec PyMuPDF
#         doc = fitz.open(tmp_path)
#         text = ""
#         for page in doc:
#             text += page.get_text() + "\n"
#         doc.close()  

#         # Extraire les informations
#         invoice_data = extract_invoice_data_Aml(text)
#         all_data[file.filename] = invoice_data

#         print(f"✅ Traité {file.filename}:")
#         print(f"✅ Traité {file.filename} -> {all_data}")

#         os.remove(tmp_path)  # Supprimer temporaire

#     return all_data






def extract_invoice_data_Aml(text):
    data = {
        "N_CL_Transp": "47311645",
        "N_DOC_Externe": None,
        "Remorque": [],
        "Date": None,
        "Total": None
    }

    lines = text.strip().split('\n')

    # Facture ID - recherche plus robuste
    for i, line in enumerate(lines):
        if "Facture" in line.strip() and i + 1 < len(lines):
            next_line = lines[i + 1].strip()
            if next_line and not any(keyword in next_line for keyword in ['payable', ':', 'à']):
                data["N_DOC_Externe"] = next_line
                break

    # Date (format JJ/MM/AA ou JJ/MM/AAAA)
    date_pattern = r'(\d{2}/\d{2}/(?:\d{2}|\d{4}))'
    for line in lines:
        match = re.search(date_pattern, line)
        if match:
            data["Date"] = match.group(1)
            break

    # Remorque - recherche directe des codes de remorque
    # Les codes semblent être de format: XX123XX (2 lettres, 3 chiffres, 2 lettres)
    vehicle_pattern = r'\b[A-Z]{2}\d{3}[A-Z]{2}\b'
    vehicle_codes = re.findall(vehicle_pattern, text)
    for code in vehicle_codes:
        if code not in data["Remorque"]:
            data["Remorque"].append(code)

    # Si on ne trouve pas avec le pattern, chercher dans la section appropriée
    if not data["Remorque"]:
        in_merchandise_section = False
        for line in lines:
            line_clean = line.strip()
            if not line_clean:
                continue
            if any(keyword in line_clean.upper() for keyword in ['REMOLQUE', 'CC']):
                in_merchandise_section = True
                # Essayer d'extraire le code directement de cette ligne
                codes_in_line = re.findall(r'[A-Z]{2}\d{3,}[A-Z]{2,}', line_clean)
                for code in codes_in_line:
                    if code not in data["Remorque"]:
                        data["Remorque"].append(code)
                continue
            if re.search(r'FRET|BOS|FUEL|SURCHARGE|EMISSIONS|T-3|TOTAL', line_clean.upper()):
                in_merchandise_section = False
                continue
            if in_merchandise_section:
                codes_in_line = re.findall(r'[A-Z]{2}\d{3,}[A-Z]{2,}', line_clean)
                for code in codes_in_line:
                    if code not in data["Remorque"]:
                        data["Remorque"].append(code)

    # Total - recherche plus précise
    # Chercher spécifiquement autour du mot "TOTAL"
    total_found = False
    for i, line in enumerate(lines):
        if "TOTAL" in line.upper():
            # Regarder cette ligne et les suivantes pour trouver le montant
            for j in range(i, min(i+3, len(lines))):
                numeric_pattern = r'(\d{1,3}(?:\.\d{3})*,\d{2})'
                match = re.search(numeric_pattern, lines[j])
                if match:
                    data["Total"] = match.group(1)
                    total_found = True
                    break
            if total_found:
                break
    
    # Si on n'a pas trouvé avec la méthode ci-dessus, utiliser l'ancienne méthode
    if not data["Total"]:
        numeric_pattern = r'(\d{1,3}(?:\.\d{3})*,\d{2})'
        numeric_values = re.findall(numeric_pattern, text)
        if numeric_values:
            # Prendre la plus grande valeur numérique (probablement le total)
            values_as_float = [float(val.replace('.', '').replace(',', '.')) for val in numeric_values]
            max_index = values_as_float.index(max(values_as_float))
            data["Total"] = numeric_values[max_index]

    return data


# ------------------ Traitement des PDFs page par page ------------------
def process_pdfs_from_files_aml(files):
    all_data = {}

    for file in files:
        # Sauvegarder fichier temporaire
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            file.save(tmp.name)
            tmp_path = tmp.name

        # Lire PDF avec PyMuPDF
        doc = fitz.open(tmp_path)
        invoices_data = []
        
        # Traiter chaque page séparément
        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text()
            
            # Vérifier si cette page contient une facture AML
            if any(keyword in text for keyword in ["AFRICA MOROCCO LINK", "Facture payable", "FRET", "TOTAL:"]):
                invoice_data = extract_invoice_data_Aml(text)
                
                # Ne conserver que les factures avec des données valides
                if invoice_data["Remorque"] or invoice_data["total"]:
                    invoices_data.append(invoice_data)
        
        doc.close()
        
        # Stocker les données (une entrée par facture trouvée dans le PDF)
        if invoices_data:
            all_data[file.filename] = invoices_data
            print(f"✅ Traité {file.filename}: {len(invoices_data)} facture(s) trouvée(s)")
            for i, invoice in enumerate(invoices_data):
                print(f"  Facture {i+1}: {invoice}")
        else:
            print(f"❌ Aucune facture trouvée dans {file.filename}")
        
        os.remove(tmp_path)  # Supprimer temporaire

    return all_data


###################dfds########################




def extract_invoice_data_Dfds(text):
    data = {
        "Invoice_Number": None,
        "Date": None,
        "Plate": None,
        "Total": None
    }

    lines = text.strip().split('\n')

    # Invoice number (ex: TA25043785) - recherche plus robuste
    for line in lines:
        invoice_match = re.search(r'\bTA\d+\b', line)
        if invoice_match:
            data["Invoice_Number"] = invoice_match.group(0)
            break

    # Date (dd/mm/yyyy ou dd/mm/yy) - recherche dans toutes les lignes
    for line in lines:
        date_match = re.search(r'(\d{2}/\d{2}/\d{4})', line)
        if not date_match:
            date_match = re.search(r'(\d{2}/\d{2}/\d{2})', line)
        if date_match:
            data["Date"] = date_match.group(1)
            break

    # Plate (ex: CF909GR) - recherche avec contexte
    plate_found = False
    for line in lines:
        plate_match = re.search(r'\b[A-Z]{1,3}\d{3,4}[A-Z]{1,3}\b', line)
        if plate_match:
            data["Plate"] = plate_match.group(0)
            plate_found = True
            break
    
    # Si pas trouvé avec le pattern simple, chercher avec contexte
    if not plate_found:
        for i, line in enumerate(lines):
            if any(keyword in line.upper() for keyword in ['PLATE', 'IMMAT', 'VEHICLE', 'CAMION']):
                # Regarder cette ligne et les suivantes
                for j in range(i, min(i+3, len(lines))):
                    plate_match = re.search(r'[A-Z]{1,3}\d{3,4}[A-Z]{1,3}', lines[j])
                    if plate_match:
                        data["Plate"] = plate_match.group(0)
                        break
                if data["Plate"]:
                    break

    # Total - recherche plus précise autour du mot "TOTAL" ou "MAD"
    total_found = False
    for i, line in enumerate(lines):
        if any(keyword in line.upper() for keyword in ['TOTAL', 'MAD', 'AMOUNT', 'MONTANT']):
            # Regarder cette ligne et les suivantes pour trouver le montant
            for j in range(i, min(i+4, len(lines))):
                total_match = re.search(r'(\d{1,3}(?:\.\d{3})*,\d{2})', lines[j])
                if total_match:
                    data["Total"] = total_match.group(1)
                    total_found = True
                    break
            if total_found:
                break
    
    # Si on n'a pas trouvé avec la méthode contextuelle
    if not data["Total"]:
        total_match = re.search(r'(\d{1,3}(?:\.\d{3})*,\d{2})\s*MAD', text)
        if total_match:
            data["Total"] = total_match.group(1)

    return data


# ------------------ Traitement des PDFs page par page ------------------
def process_pdfs_from_files_dfds(files):
    all_data = {}

    for file in files:
        # Sauvegarder fichier temporaire
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            file.save(tmp.name)
            tmp_path = tmp.name

        # Lire PDF avec PyMuPDF
        doc = fitz.open(tmp_path)
        invoices_data = []
        
        # Traiter chaque page séparément
        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text()
            
            # Vérifier si cette page contient une facture DFDS
            if any(keyword in text for keyword in ["TA", "MAD", "DFDS", "TOTAL", "Invoice"]):
                invoice_data = extract_invoice_data_Dfds(text)
                
                # Ne conserver que les factures avec des données valides
                if any([invoice_data["Invoice_Number"], invoice_data["Plate"], invoice_data["Total"]]):
                    invoices_data.append(invoice_data)
        
        doc.close()
        
        # Stocker les données (une entrée par facture trouvée dans le PDF)
        if invoices_data:
            all_data[file.filename] = invoices_data
            print(f"✅ Traité {file.filename}: {len(invoices_data)} facture(s) trouvée(s)")
            for i, invoice in enumerate(invoices_data):
                print(f"  Facture {i+1}: {invoice}")
        else:
            print(f"❌ Aucune facture DFDS trouvée dans {file.filename}")
        
        os.remove(tmp_path)  # Supprimer temporaire

    return all_data






# ------------------ API Flask pour DFDS ------------------
@app.route('/transfer_dfds', methods=['POST'])
def transfer_dfds():
    try:
        if 'files' not in request.files:
            return jsonify({"status": "error", "message": "Aucun fichier reçu"}), 400

        files = request.files.getlist('files')
        results = process_pdfs_from_files_dfds(files)

        return jsonify({"status": "success", "rows": len(results), "data": results}), 200

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500





# ------------------ API Flask ------------------
@app.route('/transfer_aml', methods=['POST'])
def transfer_aml():
    try:
        if 'files' not in request.files:
            return jsonify({"status": "error", "message": "Aucun fichier reçu"}), 400

        files = request.files.getlist('files')
        results = process_pdfs_from_files_aml(files)

        return jsonify({"status": "success", "rows": len(results), "data": results}), 200

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500





# ------------------ API Flask ------------------
@app.route('/transfer_agence', methods=['POST'])
def transfer_agence():
    try:
        if 'files' not in request.files:
            return jsonify({"status": "error", "message": "Aucun fichier reçu"}), 400

        files = request.files.getlist('files')
        results = process_pdfs_from_files_agence(files)
        return jsonify({"status": "success", "rows": len(results), "data": results}), 200

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8088, debug=True)




# source venv/Scripts/activate


