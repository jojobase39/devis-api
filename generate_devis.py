#!/usr/bin/env python3
"""
Générateur de devis PDF - SARL ETIENNE GARNIER
Reproduction fidèle avec les vraies images (logo + badges RGE)
"""

import json
import sys
import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                 TableStyle, HRFlowable, KeepTogether, Image)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT, TA_JUSTIFY
from reportlab.pdfgen import canvas

WIDTH, HEIGHT = A4
MARGIN = 12 * mm

# Chemins des images (même dossier que ce script)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LOGO_MAISON   = os.path.join(SCRIPT_DIR, 'logo_maison.jpg')
LOGO_QUALIPAC = os.path.join(SCRIPT_DIR, 'logo_qualipac.jpg')
LOGO_QUALIBOIS= os.path.join(SCRIPT_DIR, 'logo_qualibois.jpg')
LOGO_QUALIPV  = os.path.join(SCRIPT_DIR, 'logo_qualipv.jpg')
LOGO_QUALIPAC2= os.path.join(SCRIPT_DIR, 'logo_qualipac2.jpg')

# Couleurs
DARK          = colors.HexColor('#1a1a1a')
LIGHT_GRAY    = colors.HexColor('#f0f0f0')
BORDER_COLOR  = colors.HexColor('#999999')
RED_SIG       = colors.HexColor('#8b0000')

COMPANY = {
    "nom": "SARL ETIENNE GARNIER",
    "activite": "CHAUFFAGE SANITAIRE PHOTOVOLTAIQUE",
    "adresse": "4 rue de la fin du chene - 39300 CIZE",
    "tel": "06.75.35.53.49",
    "mobile": "06.48.38.60.61",
    "email": "etiennegarnier@outlook.com",
    "siret": "903 568 558 000 14",
    "tva_intra": "FR43903568558",
    "ape": "4322A",
    "rcs": "903568558",
    "capital": "6 000 €",
    "iban": "FR76 1250 6390 0656 5329 2124 046",
    "bic": "AGRIFRPP825",
    "assurance": "RC PRO et Décennale N°731808560001 - GROUPAMA (CHAMPAGNOLE)",
    "gerant": "Nicolas GARNIER",
    "site_assurance": "www.secure-artisans.fr",
    "code_assurance": "CAP39A0006956"
}

CONDITIONS_PAIEMENT = ("30 % à la signature du devis, 40 % en situation, 30 % à la réception du chantier.\n"
                        "Paiement en euros par chèque ou virement à réception de facture.")

MENTIONS_LEGALES = (
    "Nos attestations d'assurance, nos tarifs de dépannage sont disponibles sur www.secure-artisans.fr "
    "avec le code CAP39A0006956. Le prix du marché est fixé par le devis, modifié le cas échéant par avenants. "
    "La formule de variation est fixée selon les modalités suivantes : P=P0 x (I/I0). P = prix actualisé HT ; "
    "P0 = prix initial HT ; I = valeur de l'indice (ou des indices) publié à la date de facturation des travaux ; "
    "I0 = valeur de l'indice (ou des indices) publié à la date du devis. Indice(s) ou Index retenu(s) : BT paru "
    "dans le Bâtiment Artisanal.\nLes prix sont établis sur la base des taux de TVA en vigueur au moment de l'offre. "
    "La TVA applicable est celle en vigueur à la date de facturation. Toute variation intervenant sur les taux de TVA "
    "sera répercutée sur le prix TTC.Sans règlement des situations ou acomptes des travaux, les travaux pourront être "
    "suspendus. Devis valable uniquement pour l'ensemble des prestations.\n"
    "Toute mention manuscrite dans le corps du devis entraine la nullité."
)

FOOTER_TEXT = (
    "SARL ETIENNE GARNIER - 4 rue de la fin du chene - 39300 CIZE\n"
    "SIRET : 903 568 558 000 14 - TVA Intra : FR43903568558 (TVA sur encaissements) - "
    "APE : 4322A - N° RCS : 903568558 à 903568558 - SARL au capital de 6000 €\n"
    "IBAN : FR76 1250 6390 0656 5329 2124 046 - BIC : AGRIFRPP825 - "
    "Assurance RC PRO et Décennale N°731808560001 - GROUPAMA (CHAMPAGNOLE)."
)


class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for i, state in enumerate(self._saved_page_states):
            self.__dict__.update(state)
            self._draw_footer(i + 1, num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def _draw_footer(self, page_num, total_pages):
        self.saveState()
        self.setStrokeColor(BORDER_COLOR)
        self.setLineWidth(0.5)
        self.line(MARGIN, 20 * mm, WIDTH - MARGIN, 20 * mm)
        self.setFont('Helvetica', 5.5)
        self.setFillColor(colors.HexColor('#444444'))
        lines = FOOTER_TEXT.split('\n')
        y = 16 * mm
        for line in reversed(lines):
            self.drawCentredString(WIDTH / 2, y, line)
            y += 6.5
        self.drawRightString(WIDTH - MARGIN, 10 * mm, f"{page_num}/{total_pages}")
        self.restoreState()


def generate_devis(data: dict, output_path: str):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=MARGIN,
        leftMargin=MARGIN,
        topMargin=8 * mm,
        bottomMargin=28 * mm
    )

    # ── STYLES ──
    s_company_name = ParagraphStyle('CN', fontSize=13, fontName='Helvetica-Bold',
                                     alignment=TA_CENTER, textColor=DARK, spaceAfter=2)
    s_company_sub  = ParagraphStyle('CS', fontSize=9, fontName='Helvetica-Bold',
                                     alignment=TA_CENTER, textColor=DARK, spaceAfter=4)
    s_normal = ParagraphStyle('N', fontSize=8, fontName='Helvetica', textColor=DARK, leading=11)
    s_bold   = ParagraphStyle('B', fontSize=8, fontName='Helvetica-Bold', textColor=DARK)
    s_center = ParagraphStyle('C', fontSize=8, fontName='Helvetica', alignment=TA_CENTER, textColor=DARK)
    s_small  = ParagraphStyle('S', fontSize=7, fontName='Helvetica',
                               textColor=colors.HexColor('#444444'), leading=9)
    s_justify= ParagraphStyle('J', fontSize=7.5, fontName='Helvetica',
                               alignment=TA_JUSTIFY, textColor=DARK, leading=10.5)
    s_table_hdr = ParagraphStyle('TH', fontSize=8, fontName='Helvetica-Bold',
                                  alignment=TA_CENTER, textColor=DARK)
    s_table_cell= ParagraphStyle('TC', fontSize=8, fontName='Helvetica', textColor=DARK, leading=10)
    s_red_bold  = ParagraphStyle('RB', fontSize=8, fontName='Helvetica-Bold', textColor=RED_SIG)

    story = []

    # ════════════════════════════════════════════
    # EN-TÊTE : 3 colonnes
    # ════════════════════════════════════════════

    # ── Col 1 : Logo maison + infos contact ──
    logo_img = Image(LOGO_MAISON, width=22*mm, height=19*mm)

    col1_rows = [
        [logo_img],
        [Paragraph(f"Tél : {COMPANY['tel']}", s_normal)],
        [Paragraph(f"Mobile : {COMPANY['mobile']}", s_normal)],
        [Paragraph(f"Courriel : {COMPANY['email']}", s_normal)],
        [Paragraph("QUALIBOIS AIR ET EAU N°66196", s_normal)],
        [Paragraph("QUALIPAC N°66196", s_normal)],
        [Paragraph("QUALIPV N°66196", s_normal)],
    ]
    col1 = Table(col1_rows, colWidths=[56*mm])
    col1.setStyle(TableStyle([
        ('LEFTPADDING',   (0,0),(-1,-1), 4),
        ('RIGHTPADDING',  (0,0),(-1,-1), 4),
        ('TOPPADDING',    (0,0),(-1,-1), 1),
        ('BOTTOMPADDING', (0,0),(-1,-1), 1),
        ('BOX',           (0,0),(-1,-1), 0.5, BORDER_COLOR),
    ]))

    # ── Col 2 : Nom entreprise + badges RGE ──
    badge_pac  = Image(LOGO_QUALIPAC,  width=28*mm, height=20*mm)
    badge_bois = Image(LOGO_QUALIBOIS, width=28*mm, height=22*mm)

    badges_row = Table([[badge_pac, badge_bois]], colWidths=[30*mm, 30*mm])
    badges_row.setStyle(TableStyle([
        ('ALIGN',   (0,0),(-1,-1), 'CENTER'),
        ('VALIGN',  (0,0),(-1,-1), 'MIDDLE'),
        ('LEFTPADDING',  (0,0),(-1,-1), 2),
        ('RIGHTPADDING', (0,0),(-1,-1), 2),
    ]))

    col2_rows = [
        [Paragraph(COMPANY['nom'], s_company_name)],
        [Paragraph(COMPANY['activite'], s_company_sub)],
        [badges_row],
    ]
    col2 = Table(col2_rows, colWidths=[62*mm])
    col2.setStyle(TableStyle([
        ('LEFTPADDING',   (0,0),(-1,-1), 4),
        ('RIGHTPADDING',  (0,0),(-1,-1), 4),
        ('TOPPADDING',    (0,0),(-1,-1), 3),
        ('BOTTOMPADDING', (0,0),(-1,-1), 3),
        ('ALIGN',   (0,0),(-1,-1), 'CENTER'),
        ('VALIGN',  (0,0),(-1,-1), 'MIDDLE'),
    ]))

    # ── Col 3 : Infos client ──
    client = data.get('client', {})
    col3_rows = [
        [Paragraph(f"<b>{client.get('nom', '')}</b>", s_bold)],
        [Paragraph(client.get('adresse', ''), s_normal)],
        [Paragraph(f"{client.get('code_postal', '')} {client.get('ville', '')}", s_normal)],
        [Paragraph(client.get('pays', 'france'), s_normal)],
    ]
    if client.get('tel'):
        col3_rows.append([Paragraph(client['tel'], s_normal)])

    col3 = Table(col3_rows, colWidths=[58*mm])
    col3.setStyle(TableStyle([
        ('LEFTPADDING',   (0,0),(-1,-1), 6),
        ('RIGHTPADDING',  (0,0),(-1,-1), 4),
        ('TOPPADDING',    (0,0),(-1,-1), 2),
        ('BOTTOMPADDING', (0,0),(-1,-1), 2),
    ]))

    # Assemblage en-tête
    header = Table([[col1, col2, col3]], colWidths=[58*mm, 64*mm, 60*mm])
    header.setStyle(TableStyle([
        ('VALIGN',        (0,0),(-1,-1), 'TOP'),
        ('LEFTPADDING',   (0,0),(-1,-1), 0),
        ('RIGHTPADDING',  (0,0),(-1,-1), 0),
        ('TOPPADDING',    (0,0),(-1,-1), 0),
        ('BOTTOMPADDING', (0,0),(-1,-1), 0),
    ]))
    story.append(header)
    story.append(Spacer(1, 2*mm))

    # ════════════════════════════════════════════
    # LIGNE DEVIS N° + DATE + badges QualiPv/QualiPac
    # ════════════════════════════════════════════
    num_devis  = data.get('numero', 'XXXX')
    date_devis = data.get('date', datetime.now().strftime('%d/%m/%Y'))

    badge_pv   = Image(LOGO_QUALIPV,   width=22*mm, height=16*mm)
    badge_pac2 = Image(LOGO_QUALIPAC2, width=22*mm, height=16*mm)

    devis_label = Table(
        [['Devis'], [f"N° {num_devis}", date_devis]],
        colWidths=[28*mm, 34*mm]
    )
    devis_label.setStyle(TableStyle([
        ('SPAN',      (0,0),(1,0)),
        ('BOX',       (0,0),(-1,-1), 0.5, BORDER_COLOR),
        ('INNERGRID', (0,1),(-1,1), 0.5, BORDER_COLOR),
        ('LINEBELOW', (0,0),(1,0), 0.5, BORDER_COLOR),
        ('ALIGN',     (0,0),(-1,-1), 'CENTER'),
        ('VALIGN',    (0,0),(-1,-1), 'MIDDLE'),
        ('FONTNAME',  (0,0),(-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',  (0,0),(-1,-1), 8),
        ('BACKGROUND',(0,0),(-1,0), LIGHT_GRAY),
        ('TOPPADDING',    (0,0),(-1,-1), 4),
        ('BOTTOMPADDING', (0,0),(-1,-1), 4),
    ]))

    badges_devis = Table([[badge_pv, badge_pac2]], colWidths=[24*mm, 24*mm])
    badges_devis.setStyle(TableStyle([
        ('ALIGN',  (0,0),(-1,-1), 'CENTER'),
        ('VALIGN', (0,0),(-1,-1), 'MIDDLE'),
        ('LEFTPADDING',  (0,0),(-1,-1), 1),
        ('RIGHTPADDING', (0,0),(-1,-1), 1),
    ]))

    devis_row = Table([[devis_label, badges_devis, '']], colWidths=[65*mm, 52*mm, 65*mm])
    devis_row.setStyle(TableStyle([
        ('VALIGN',        (0,0),(-1,-1), 'MIDDLE'),
        ('LEFTPADDING',   (0,0),(-1,-1), 0),
        ('RIGHTPADDING',  (0,0),(-1,-1), 0),
    ]))
    story.append(devis_row)
    story.append(Spacer(1, 3*mm))

    # ════════════════════════════════════════════
    # OBJET / DESCRIPTION
    # ════════════════════════════════════════════
    objet = data.get('description', '')
    tel_chantier = data.get('tel_chantier', '')
    desc_row = Table(
        [[Paragraph(objet, s_normal), Paragraph(tel_chantier, s_normal)]],
        colWidths=[140*mm, 42*mm]
    )
    desc_row.setStyle(TableStyle([
        ('VALIGN',  (0,0),(-1,-1), 'TOP'),
        ('ALIGN',   (1,0),(1,0), 'RIGHT'),
        ('LEFTPADDING',  (0,0),(-1,-1), 0),
        ('RIGHTPADDING', (0,0),(-1,-1), 0),
    ]))
    story.append(desc_row)
    story.append(Spacer(1, 3*mm))

    # ════════════════════════════════════════════
    # TABLEAU PRESTATIONS
    # ════════════════════════════════════════════
    col_widths = [88*mm, 13*mm, 11*mm, 18*mm, 18*mm, 13*mm, 19*mm]

    header_row = [
        Paragraph('<b>Libellé</b>', s_table_hdr),
        Paragraph('<b>Qté</b>', s_table_hdr),
        Paragraph('<b>U</b>', s_table_hdr),
        Paragraph('<b>PU HT</b>', s_table_hdr),
        Paragraph('<b>Total HT</b>', s_table_hdr),
        Paragraph('<b>TAUX</b>', s_table_hdr),
        Paragraph('<b>Total</b>', s_table_hdr),
    ]

    table_data = [header_row]
    lignes = data.get('lignes', [])
    total_ht = 0.0

    for ligne in lignes:
        libelle   = ligne.get('libelle', '')
        qte       = float(ligne.get('qte', 1))
        unite     = ligne.get('unite', 'forf')
        pu_ht     = float(ligne.get('pu_ht', 0))
        taux_tva  = float(ligne.get('taux_tva', 10))
        t_ht      = qte * pu_ht
        t_ttc     = t_ht * (1 + taux_tva / 100)
        total_ht += t_ht

        row = [
            Paragraph(libelle, s_table_cell),
            Paragraph(f"{qte:.2f}",     s_center),
            Paragraph(unite,             s_center),
            Paragraph(f"{pu_ht:,.2f}".replace(',', ' '),  s_center),
            Paragraph(f"{t_ht:,.2f}".replace(',', ' '),   s_center),
            Paragraph(f"{taux_tva:.2f}", s_center),
            Paragraph(f"{t_ttc:,.2f}".replace(',', ' '),  s_center),
        ]
        table_data.append(row)

    row_bgs = []
    for i in range(1, len(table_data)):
        bg = colors.white if i % 2 == 1 else LIGHT_GRAY
        row_bgs.append(('BACKGROUND', (0, i), (-1, i), bg))

    prest_table = Table(table_data, colWidths=col_widths, repeatRows=1)
    prest_table.setStyle(TableStyle([
        ('BOX',       (0,0),(-1,-1), 0.5, BORDER_COLOR),
        ('INNERGRID', (0,0),(-1,-1), 0.3, BORDER_COLOR),
        ('BACKGROUND',(0,0),(-1,0), LIGHT_GRAY),
        ('FONTSIZE',  (0,0),(-1,-1), 8),
        ('VALIGN',    (0,0),(-1,-1), 'TOP'),
        ('TOPPADDING',    (0,0),(-1,-1), 3),
        ('BOTTOMPADDING', (0,0),(-1,-1), 3),
        ('LEFTPADDING',   (0,0),(-1,-1), 3),
        ('RIGHTPADDING',  (0,0),(-1,-1), 3),
    ] + row_bgs))

    story.append(prest_table)
    story.append(Spacer(1, 5*mm))

    # ════════════════════════════════════════════
    # TOTAUX
    # ════════════════════════════════════════════
    taux_principal = float(data.get('taux_tva', 10))
    montant_tva    = total_ht * taux_principal / 100
    total_ttc      = total_ht + montant_tva

    # Bloc SARL logo pour filigrane (petit) dans la zone totaux
    sarl_logo = Image(LOGO_MAISON, width=14*mm, height=12*mm)

    totaux_left_content = [
        [Paragraph(f"Détail TVA\n{taux_principal:.2f}% : {montant_tva:,.2f} €".replace(',', ' '), s_normal),
         sarl_logo],
        [Paragraph(CONDITIONS_PAIEMENT, s_small), ''],
    ]
    totaux_left = Table(totaux_left_content, colWidths=[80*mm, 16*mm])
    totaux_left.setStyle(TableStyle([
        ('VALIGN',  (0,0),(-1,-1), 'TOP'),
        ('ALIGN',   (1,0),(1,0), 'RIGHT'),
        ('LEFTPADDING',  (0,0),(-1,-1), 0),
        ('RIGHTPADDING', (0,0),(-1,-1), 2),
        ('TOPPADDING',   (0,0),(-1,-1), 1),
        ('BOTTOMPADDING',(0,0),(-1,-1), 1),
    ]))

    totaux_right = Table(
        [
            ['TOTAL HT',   f"{total_ht:,.2f} €".replace(',', ' ')],
            ['Montant TVA', f"{montant_tva:,.2f} €".replace(',', ' ')],
            ['Total TTC',   f"{total_ttc:,.2f} €".replace(',', ' ')],
        ],
        colWidths=[46*mm, 36*mm]
    )
    totaux_right.setStyle(TableStyle([
        ('BOX',       (0,0),(-1,-1), 0.5, BORDER_COLOR),
        ('INNERGRID', (0,0),(-1,-1), 0.3, BORDER_COLOR),
        ('FONTNAME',  (0,0),(-1,1), 'Helvetica'),
        ('FONTNAME',  (0,2),(-1,2), 'Helvetica-Bold'),
        ('FONTSIZE',  (0,0),(-1,-1), 8),
        ('ALIGN',     (1,0),(1,-1), 'RIGHT'),
        ('VALIGN',    (0,0),(-1,-1), 'MIDDLE'),
        ('TOPPADDING',    (0,0),(-1,-1), 5),
        ('BOTTOMPADDING', (0,0),(-1,-1), 5),
        ('LEFTPADDING',   (0,0),(-1,-1), 5),
        ('RIGHTPADDING',  (0,0),(-1,-1), 5),
        ('BACKGROUND',(0,2),(-1,2), LIGHT_GRAY),
        ('BACKGROUND',(0,0),(0,-1), colors.HexColor('#f8f8f8')),
    ]))

    totaux_table = Table([[totaux_left, totaux_right]], colWidths=[98*mm, 84*mm])
    totaux_table.setStyle(TableStyle([
        ('VALIGN',        (0,0),(-1,-1), 'TOP'),
        ('LEFTPADDING',   (0,0),(-1,-1), 0),
        ('RIGHTPADDING',  (0,0),(-1,-1), 0),
    ]))
    story.append(totaux_table)
    story.append(Spacer(1, 5*mm))

    # ════════════════════════════════════════════
    # MENTIONS LÉGALES
    # ════════════════════════════════════════════
    story.append(HRFlowable(width='100%', thickness=0.5, color=BORDER_COLOR))
    story.append(Spacer(1, 2*mm))
    story.append(Paragraph(MENTIONS_LEGALES, s_justify))
    story.append(Spacer(1, 4*mm))

    # ════════════════════════════════════════════
    # ATTESTATIONS TVA
    # ════════════════════════════════════════════
    story.append(Paragraph(
        "Pour bénéficier du taux réduit à 10%, vous devez attester que vos travaux sont conformes aux critères "
        "d'éligibilité en cochant les cases 1,2 et 3.Pour bénéficier du taux réduit à 5,5%, vous devez attester "
        "que vos travaux sont conformes aux critères d'éligibilité en cochant la case 4.", s_justify))
    story.append(Spacer(1, 3*mm))

    attestations = [
        "O 1) J'atteste que les travaux portent sur un immeuble affecté exclusivement à l'habitation achevé depuis "
        "plus de 2 ans et dont la destination est affectée à au moins 50% à l'habitation.",

        "O 2) J'atteste que sur la période de deux ans précédant ou suivant la réalisation des travaux, ceux-ci "
        "n'affectent pas à plus de 50% les fondations, les éléments de résistance et de rigidité de l'ouvrage "
        "ainsi que les façades. De plus, j'atteste que certains éléments du second œuvre ne rendent pas à l'état "
        "neuf les deux tiers ou plus de chacun de ces éléments.",

        "O 3) J'atteste que les travaux n'entraînent pas une augmentation de la construction existante de plus de "
        "10%, ne surélèvent pas ou n'additionnent pas la construction.",

        "O 4) J'atteste que les travaux visent à améliorer la qualité énergétique du logement et respectent les "
        "caractéristiques de performances minimales fixées par arrêté ou qu'il s'agit de travaux induits "
        "indissociablement liés à des travaux d'amélioration énergétique :",
    ]
    for att in attestations:
        story.append(Paragraph(att, s_justify))
        story.append(Spacer(1, 2*mm))

    story.append(Spacer(1, 2*mm))
    story.append(Paragraph(
        "Vous pouvez consulter l'article 18 bis de l'annexe IV du CGI pour retrouver les critères de performances minimales.",
        s_justify))
    story.append(Spacer(1, 4*mm))

    # ════════════════════════════════════════════
    # SIGNATURE
    # ════════════════════════════════════════════
    story.append(Paragraph(
        f"En signant ce devis, je reconnais avoir pris connaissance des conditions générales de marchés disponibles "
        f"sur {COMPANY['site_assurance']} avec le code {COMPANY['code_assurance']} et accepte que mes coordonnées "
        f"(mail, téléphone) soient conservées dans l'outil informatique de l'entreprise.", s_justify))
    story.append(Spacer(1, 1*mm))
    story.append(Paragraph(
        f"Signature du client précédée de  la mention                    {COMPANY['gerant']}", s_justify))
    story.append(Spacer(1, 3*mm))
    story.append(Paragraph('"\'\'Bon pour accord et commande de travaux. Devis reçu avant travaux\'\'"', s_red_bold))
    story.append(Spacer(1, 5*mm))
    story.append(Paragraph("A................................................ le ......................", s_normal))
    story.append(Spacer(1, 4*mm))
    story.append(Paragraph("TVA due sur l'encaissement", s_small))
    story.append(Paragraph("RGE QUALIPAC N°QPAC/66196", s_small))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"✅ PDF généré : {output_path}")


if __name__ == '__main__':
    test_data = {
        "numero": "1347-26",
        "date": datetime.now().strftime('%d/%m/%Y'),
        "description": "Remplacement chauffe-eau mural 150 litres - 2ème étage sans ascenseur, accès difficile",
        "tel_chantier": "06.95.86.37.41",
        "taux_tva": 5.5,
        "client": {
            "nom": "M. Dupont Jean",
            "adresse": "12 rue des Lilas",
            "code_postal": "39000",
            "ville": "LONS-LE-SAUNIER",
            "pays": "france",
            "tel": "06.12.34.56.78"
        },
        "lignes": [
            {
                "libelle": "DEMONTAGE ET ENLEVEMENT CHAUDIERE gaz EXISTANTE",
                "qte": 1, "unite": "forf", "pu_ht": 150.00, "taux_tva": 5.5
            },
            {
                "libelle": "CHAUFFE-EAU MURAL ATLANTIC 150L\nChauffe-eau mural électrique blindé 150 litres\nGroupe de sécurité inox\nSiphon de groupe\nVase expansion sanitaire",
                "qte": 1, "unite": "unit", "pu_ht": 650.00, "taux_tva": 5.5
            },
            {
                "libelle": "FOURNITURES ET MAIN D'OEUVRE :\nDépose ancien chauffe-eau\nInstallation nouveau chauffe-eau mural\nRaccordements hydrauliques et électriques\nAccès escalier étroit 2ème étage\n+ accessoires (tuyaux, raccords, fixations)",
                "qte": 1, "unite": "forf", "pu_ht": 325.00, "taux_tva": 5.5
            }
        ]
    }
    output = '/sessions/quirky-wizardly-babbage/mnt/iPod Photo Cache/devis_test.pdf'
    generate_devis(test_data, output)
