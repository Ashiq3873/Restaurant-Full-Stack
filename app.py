from flask import Flask, render_template, request, send_file
from pymongo import MongoClient

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

from datetime import datetime

import os

app = Flask(__name__)

# =========================================
# MongoDB Connection
# =========================================

client = MongoClient("mongodb://localhost:27017/")

db = client["restaurant_bills"]

collection = db["bills"]

# =========================================
# Home Route
# =========================================

@app.route("/")
def home():

    return render_template("index.html")

# =========================================
# Generate Bill Route
# =========================================

@app.route("/generate_bill", methods=["POST"])
def generate_bill():

    # =========================
    # Get JSON Data
    # =========================

    data = request.json

    customer_name = data["customer_name"]
    customer_phone = data["customer_phone"]
    items = data["items"]
    grand_total = data["grand_total"]

    # =========================
    # Generate Bill Number
    # =========================

    bill_no = datetime.now().strftime("%Y%m%d%H%M%S")

    # =========================
    # Save to MongoDB
    # =========================

    bill_data = {

        "bill_no": bill_no,

        "customer_name": customer_name,

        "customer_phone": customer_phone,

        "items": items,

        "grand_total": grand_total,

        "date": datetime.now()
    }

    collection.insert_one(bill_data)

    # =========================
    # Create PDF Folder
    # =========================

    if not os.path.exists("generated_bills"):

        os.makedirs("generated_bills")

    # =========================
    # PDF File Name
    # =========================

    file_name = f"generated_bills/{bill_no}.pdf"

    # =========================
    # Create PDF Document
    # =========================

    doc = SimpleDocTemplate(

        file_name,

        rightMargin=30,
        leftMargin=30,

        topMargin=30,
        bottomMargin=18
    )

    styles = getSampleStyleSheet()

    elements = []

    # =========================================
    # Restaurant Title
    # =========================================

    title = Paragraph(

        """
        <font size='24' color='blue'>
        <b>BABY GAME THEME RESTAURANT</b>
        </font>
        """,

        styles['Title']
    )

    elements.append(title)

    elements.append(Spacer(1, 20))

    # =========================================
    # Bill Details
    # =========================================

    details = Paragraph(

        f"""
        <b>Bill No:</b> {bill_no}<br/>

        <b>Date:</b>
        {datetime.now().strftime('%d-%m-%Y %H:%M')}<br/>

        <b>Customer Name:</b>
        {customer_name}<br/>

        <b>Phone Number:</b>
        {customer_phone}
        """,

        styles['BodyText']
    )

    elements.append(details)

    elements.append(Spacer(1, 20))

    # =========================================
    # Table Data
    # =========================================

    table_data = [

        ["Food Item", "Qty", "Price", "Total"]
    ]

    for item in items:

        table_data.append([

            item["item_name"],

            item["quantity"],

            f"₹{item['price']}",

            f"₹{item['total']}"
        ])

    # Grand Total Row
    table_data.append([

        "", "", "Grand Total",

        f"₹{grand_total}"
    ])

    # =========================================
    # Create Table
    # =========================================

    table = Table(

        table_data,

        colWidths=[220, 80, 100, 100]
    )

    # =========================================
    # Table Styling
    # =========================================

    table.setStyle(TableStyle([

        (
            'BACKGROUND',
            (0, 0),
            (-1, 0),
            colors.HexColor("#00bcd4")
        ),

        (
            'TEXTCOLOR',
            (0, 0),
            (-1, 0),
            colors.white
        ),

        (
            'FONTNAME',
            (0, 0),
            (-1, 0),
            'Helvetica-Bold'
        ),

        (
            'FONTSIZE',
            (0, 0),
            (-1, 0),
            14
        ),

        (
            'BOTTOMPADDING',
            (0, 0),
            (-1, 0),
            12
        ),

        (
            'BACKGROUND',
            (0, 1),
            (-1, -2),
            colors.beige
        ),

        (
            'GRID',
            (0, 0),
            (-1, -1),
            1,
            colors.black
        ),

        (
            'BACKGROUND',
            (-1, -1),
            (-1, -1),
            colors.lightgreen
        ),

        (
            'FONTNAME',
            (-1, -1),
            (-1, -1),
            'Helvetica-Bold'
        )

    ]))

    elements.append(table)

    elements.append(Spacer(1, 30))

    # =========================================
    # Footer
    # =========================================

    footer = Paragraph(

        """
        <font size='18'>
        <b>Thank You For Visiting 🎮</b>
        <br/><br/>
        Visit Again!
        </font>
        """,

        styles['Title']
    )

    elements.append(footer)

    # =========================================
    # Build PDF
    # =========================================

    doc.build(elements)

    # =========================================
    # Send PDF
    # =========================================

    return send_file(

        file_name,

        as_attachment=True
    )

# =========================================
# Run Flask App
# =========================================

if __name__ == "__main__":

    app.run(debug=True)