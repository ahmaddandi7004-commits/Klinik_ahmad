from flask import Flask, render_template, request, redirect, send_file
import mysql.connector
from fpdf import FPDF
import os
app = Flask(__name__)

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="db_rawat_inap_ahmad"
)
cursor = db.cursor(dictionary=True)

# READ
@app.route("/")
def index():
    cursor.execute("""
        SELECT t.id_transaksi_ahmad, p.nama_ahmad,
                t.total_biaya_ahmad, t.status_pembayaran_ahmad, t.tgl_ahmad
        FROM transaksi_ahmad t
        JOIN pasien_ahmad p
        ON t.id_pasien_ahmad = p.id_pasien_ahmad 
        """)
    data = cursor.fetchall()
    return render_template("index_ahmad.html", data=data)

# CREATE
@app.route("/tambah", methods=["GET","POST"])
def tambah():
    cursor.execute("SELECT id_pasien_ahmad, nama_ahmad FROM pasien_ahmad")
    pasien = cursor.fetchall()
    cursor.execute("SELECT id_rawat_ahmad, id_pasien_ahmad FROM rawat_inap_ahmad")
    rawat_inap = cursor.fetchall()
    
    if request.method == "POST":
        cursor.execute("""
            INSERT INTO transaksi_ahmad 
            (id_pasien_ahmad, id_rawat_ahmad, total_biaya_ahmad, status_pembayaran_ahmad, tgl_ahmad)
            VALUES (%s, %s, %s, %s, %s)
            """, (
                request.form["pasien"],
                request.form.get("rawat_inap", None),
                request.form["total"],
                request.form["status"],
                request.form["tgl"]
            ))
        db.commit()
        return redirect("/")
    return render_template("form_ahmad.html", pasien=pasien, rawat_inap=rawat_inap)

# UPDATE
@app.route("/edit/<id>", methods=["GET","POST"])
def edit(id):
    cursor.execute("SELECT id_pasien_ahmad, nama_ahmad FROM pasien_ahmad")
    pasien = cursor.fetchall()
    cursor.execute("SELECT id_rawat_ahmad, id_pasien_ahmad FROM rawat_inap_ahmad")
    rawat_inap = cursor.fetchall()
    
    if request.method == "POST":
        cursor.execute("""
            UPDATE transaksi_ahmad SET
                id_pasien_ahmad = %s,
                id_rawat_ahmad = %s,
                total_biaya_ahmad = %s,
                status_pembayaran_ahmad = %s,
                tgl_ahmad = %s
            WHERE id_transaksi_ahmad = %s
            """, (
                request.form["pasien"],
                request.form.get("rawat_inap", None),
                request.form["total"],
                request.form["status"],
                request.form["tgl"],
                id
            ))
        db.commit()
        return redirect("/")
    cursor.execute("SELECT * FROM transaksi_ahmad WHERE id_transaksi_ahmad = %s", (id,))
    data = cursor.fetchone()
    return render_template("update_ahmad.html", data=data, pasien=pasien, rawat_inap=rawat_inap)

# DELETE
@app.route("/hapus/<id>")
def hapus(id):
    cursor.execute("DELETE FROM transaksi_ahmad WHERE id_transaksi_ahmad = %s", (id,))
    db.commit()
    return redirect("/")

# DATA PASIEN
@app.route("/pasien")
def pasien():
    cursor.execute("SELECT * FROM pasien_ahmad")
    data = cursor.fetchall()
    return render_template("pasien_ahmad.html", pasien=data)

# CETAK PDF PASIEN
@app.route("/cetak_pasien")
def cetak_pasien():
    cursor.execute("SELECT id_pasien_ahmad, nama_ahmad FROM pasien_ahmad")
    data = cursor.fetchall()

    class PDF(FPDF):
        def header(self):
            self.set_font('DejaVu', '', 16)
            self.set_text_color(30, 64, 175)
            self.cell(0, 10, "Laporan Data Pasien", ln=True, align='C')
            self.ln(2)
            self.set_draw_color(30, 64, 175)
            self.set_line_width(1)
            self.line(10, self.get_y(), 200, self.get_y())
            self.ln(4)

        def footer(self):
            self.set_y(-15)
            self.set_font('DejaVu', '', 10)
            self.set_text_color(100, 100, 100)
            self.cell(0, 10, f'Halaman {self.page_no()}', align='C')

    pdf = PDF()
    # Tambahkan font SEBELUM add_page()
    pdf.add_font('DejaVu', '', os.path.join('fonts', 'DejaVuSans.ttf'), uni=True)
    pdf.set_font('DejaVu', '', 12)
    pdf.add_page()
    # Table header
    pdf.set_fill_color(30, 64, 175)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(40, 10, "ID Pasien", border=1, align='C', fill=True)
    pdf.cell(120, 10, "Nama Pasien", border=1, align='C', fill=True)
    pdf.ln()
    # Table body
    pdf.set_text_color(0, 0, 0)
    for row in data:
        pdf.cell(40, 10, str(row['id_pasien_ahmad']), border=1, align='C')
        pdf.cell(120, 10, row['nama_ahmad'], border=1)
        pdf.ln()
    pdf_path = "laporan_pasien.pdf"
    pdf.output(pdf_path)
    return send_file(pdf_path, as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True)