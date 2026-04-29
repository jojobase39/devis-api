#!/usr/bin/env python3
"""
API Flask - Générateur de devis PDF professionnel
SARL ETIENNE GARNIER - Chauffage Sanitaire Photovoltaïque
"""

import os
import io
import base64
import tempfile
from flask import Flask, request, jsonify, send_file
from generate_devis import generate_devis

app = Flask(__name__)

# Clé API simple pour sécuriser l'accès
API_KEY = os.environ.get('API_KEY', 'devis-garnier-2024')


def check_api_key():
    key = request.headers.get('X-API-Key') or request.args.get('api_key')
    return key == API_KEY


@app.route('/', methods=['GET'])
def home():
    return jsonify({
        "service": "API Génération Devis PDF",
        "version": "1.0",
        "status": "ok"
    })


@app.route('/generate-pdf', methods=['POST'])
def generate_pdf():
    """
    Génère un devis PDF à partir des données JSON.
    Retourne le PDF en base64.

    Body JSON attendu :
    {
        "numero": "1347-26",
        "date": "29/04/2026",
        "description": "...",
        "tel_chantier": "06...",
        "taux_tva": 5.5,
        "client": {
            "nom": "M. Dupont Jean",
            "adresse": "12 rue des Lilas",
            "code_postal": "39000",
            "ville": "LONS-LE-SAUNIER",
            "pays": "france",
            "tel": "06.12.34.56.78",
            "email": "dupont@email.com"
        },
        "lignes": [
            {
                "libelle": "Description prestation",
                "qte": 1,
                "unite": "forf",
                "pu_ht": 500.00,
                "taux_tva": 5.5
            }
        ]
    }
    """
    if not check_api_key():
        return jsonify({"error": "Clé API invalide"}), 401

    data = request.get_json()
    if not data:
        return jsonify({"error": "Données JSON manquantes"}), 400

    try:
        # Générer le PDF dans un fichier temporaire
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
            tmp_path = tmp.name

        generate_devis(data, tmp_path)

        # Lire le PDF et le convertir en base64
        with open(tmp_path, 'rb') as f:
            pdf_bytes = f.read()

        os.unlink(tmp_path)

        pdf_base64 = base64.b64encode(pdf_bytes).decode('utf-8')

        numero = data.get('numero', 'XXXX')
        client_nom = data.get('client', {}).get('nom', 'client')

        return jsonify({
            "success": True,
            "pdf_base64": pdf_base64,
            "filename": f"devis_{numero}_{client_nom.replace(' ', '_')}.pdf",
            "message": f"Devis {numero} généré avec succès"
        })

    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/generate-pdf/download', methods=['POST'])
def generate_pdf_download():
    """
    Même chose mais retourne directement le fichier PDF (téléchargement).
    """
    if not check_api_key():
        return jsonify({"error": "Clé API invalide"}), 401

    data = request.get_json()
    if not data:
        return jsonify({"error": "Données JSON manquantes"}), 400

    try:
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
            tmp_path = tmp.name

        generate_devis(data, tmp_path)

        with open(tmp_path, 'rb') as f:
            pdf_bytes = f.read()

        os.unlink(tmp_path)

        numero = data.get('numero', 'XXXX')
        client_nom = data.get('client', {}).get('nom', 'client')
        filename = f"devis_{numero}_{client_nom.replace(' ', '_')}.pdf"

        return send_file(
            io.BytesIO(pdf_bytes),
            mimetype='application/pdf',
            as_attachment=True,
            download_name=filename
        )

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
