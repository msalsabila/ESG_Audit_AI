
import streamlit as st
st.markdown("""
    <style>

    [data-testid="stSidebar"] {
        background-color: #F0F4F2;
        border-right: 1px solid #D8E2DC;
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #17365D;
    }

    [data-testid="stSidebar"] p {
        color: #44544C;
    }

    [data-testid="stSidebar"] hr {
        border-color: #D0DDD5;
    }

    </style>
""", unsafe_allow_html=True)
import io
from pypdf import PdfReader

# Library untuk membuat laporan PDF
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from xml.sax.saxutils import escape

if "teks_pdf" not in st.session_state:
    st.session_state["teks_pdf"] = ""


def desain_sampul(canvas, dokumen, nama_perusahaan, tanggal_pemeriksaan):
    canvas.saveState()

    lebar, tinggi = A4

    # Latar belakang putih
    canvas.setFillColor(colors.white)
    canvas.rect(0, 0, lebar, tinggi, fill=1, stroke=0)

    # Lengkungan dekorasi bagian atas
    canvas.setFillColor(colors.HexColor("#17365D"))
    canvas.circle(lebar + 15, tinggi - 10, 145, fill=1, stroke=0)

    canvas.setFillColor(colors.HexColor("#287A4B"))
    canvas.circle(lebar + 5, tinggi - 5, 105, fill=1, stroke=0)

    # Lengkungan dekorasi bagian bawah
    canvas.setFillColor(colors.HexColor("#17365D"))
    canvas.circle(-20, -10, 180, fill=1, stroke=0)

    canvas.setFillColor(colors.HexColor("#287A4B"))
    canvas.circle(-10, -10, 125, fill=1, stroke=0)

    # Identitas aplikasi
    canvas.setFillColor(colors.HexColor("#17365D"))
    canvas.setFont("Helvetica-Bold", 18)
    canvas.drawString(45, tinggi - 65, "ESG AUDIT AI")

    canvas.setFillColor(colors.HexColor("#287A4B"))
    canvas.setFont("Helvetica", 9)
    canvas.drawString(
        45, tinggi - 82,
        "ENVIRONMENTAL • SOCIAL • GOVERNANCE"
    )

    # Judul laporan
    canvas.setFillColor(colors.HexColor("#17365D"))
    canvas.setFont("Helvetica-Bold", 27)
    canvas.drawString(45, tinggi - 210, "LAPORAN HASIL")

    canvas.setFillColor(colors.HexColor("#287A4B"))
    canvas.drawString(45, tinggi - 248, "AUDIT ESG")

    # Keterangan
    canvas.setFillColor(colors.HexColor("#555555"))
    canvas.setFont("Helvetica", 11)
    canvas.drawString(
        45, tinggi - 280,
        "Laporan Pemeriksaan Dokumen Perusahaan"
    )
    
     # Identitas perusahaan dan tanggal pemeriksaan
    canvas.setFont("Helvetica-Bold", 10)
    canvas.setFillColor(colors.HexColor("#17365D"))
    canvas.drawString(
        45, tinggi - 380,
        f"Nama Perusahaan: {nama_perusahaan}"
    )

    canvas.setFont("Helvetica", 10)
    canvas.setFillColor(colors.HexColor("#555555"))
    canvas.drawString(
        45, tinggi - 402,
        f"Tanggal Pemeriksaan: {tanggal_pemeriksaan}"
    )
    canvas.restoreState()

def buat_pdf_laporan(judul, isi):
    buffer = io.BytesIO()

    dokumen = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=45,
        bottomMargin=45
    )

    gaya = getSampleStyleSheet()

    gaya_sampul = ParagraphStyle(
        "GayaSampul",
        parent=gaya["Title"],
        fontSize=26,
        leading=34,
        textColor=colors.HexColor("#17365D"),
        alignment=1,
        spaceAfter=20
    )

    gaya_subjudul = ParagraphStyle(
        "GayaSubjudul",
        parent=gaya["Heading2"],
        fontSize=14,
        textColor=colors.HexColor("#4776A8"),
        alignment=1,
        spaceAfter=15
    )

    gaya_identitas = ParagraphStyle(
        "GayaIdentitas",
        parent=gaya["BodyText"],
        fontSize=11,
        leading=20,
        alignment=1
    )

    gaya["Title"].fontSize = 20
    gaya["Title"].textColor = colors.HexColor("#17365D")
    gaya["Title"].alignment = 1

    konten = []

    # HALAMAN SAMPUL LAPORAN
    # Desain sampul akan digambar melalui canvas
    konten.append(Spacer(1, 700))
    konten.append(PageBreak())

    # Menghitung ringkasan KPI
    total_indikator = 0
    total_terdeteksi = 0
    total_belum = 0

    for baris_data in isi.splitlines():
        if baris_data.startswith("DATA_TABEL|"):
            bagian = baris_data.split("|")
            total_indikator += int(bagian[2])
            total_terdeteksi += int(bagian[3])
            total_belum += int(bagian[4])

    if total_indikator > 0:
        persentase = (total_terdeteksi / total_indikator) * 100
    else:
        persentase = 0

    # Mengambil identitas laporan
    nama_perusahaan = "Tidak dicantumkan"
    nama_dokumen = "Tidak dicantumkan"
    tanggal_pemeriksaan = "Tidak dicantumkan"

    for baris in isi.split("\n"):
        if baris.startswith("Nama Perusahaan:"):
            nama_perusahaan = baris.split(":", 1)[1].strip()

        elif baris.startswith("Nama Dokumen:"):
            nama_dokumen = baris.split(":", 1)[1].strip()

        elif baris.startswith("Tanggal Pemeriksaan:"):
            tanggal_pemeriksaan = baris.split(":", 1)[1].strip()

    # Identitas laporan di halaman kedua
    gaya_info = ParagraphStyle(
        "GayaInfo",
        parent=gaya["BodyText"],
        fontSize=10,
        leading=16,
        textColor=colors.HexColor("#17365D"),
        spaceAfter=5
    )

    konten.append(Paragraph(
        f"<b>Nama Perusahaan:</b> {escape(nama_perusahaan)}",
        gaya_info
    ))

    konten.append(Paragraph(
        f"<b>Nama Dokumen:</b> {escape(nama_dokumen)}",
        gaya_info
    ))

    konten.append(Paragraph(
        f"<b>Tanggal Pemeriksaan:</b> {escape(tanggal_pemeriksaan)}",
        gaya_info
    ))

    konten.append(Spacer(1, 12))

        # Judul ringkasan tabel
    gaya_ringkasan = ParagraphStyle(
        "GayaRingkasan",
        parent=gaya["Heading2"],
        fontSize=13,
        leading=18,
        textColor=colors.HexColor("#17365D"),
        spaceBefore=12,
        spaceAfter=12
    )

    konten.append(Paragraph(
        "RINGKASAN HASIL PEMERIKSAAN ESG",
        gaya_ringkasan
    ))
    
    # Tabel hasil pemeriksaan ESG
    data_tabel = [
        ["Aspek ESG", "Total", "Terdeteksi", "Belum Terdeteksi"]
    ]

    for baris in isi.split("\n"):
        if baris.startswith("DATA_TABEL|"):
            bagian = baris.split("|")
            data_tabel.append([
                bagian[1],
                bagian[2],
                bagian[3],
                bagian[4]
            ])

    tabel = Table(
        data_tabel,
        colWidths=[125, 55, 90, 120]
    )

    tabel.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#B7C9D6")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#EAF0F6")]),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))

    konten.append(tabel)
        # KARTU RINGKASAN KPI
    konten.append(Spacer(1, 20))

    data_kpi = [[
        f"TOTAL INDIKATOR\n{total_indikator}",
        f"TERDETEKSI\n{total_terdeteksi}",
        f"BELUM TERDETEKSI\n{total_belum}",
        f"CAKUPAN ESG\n{persentase:.1f}%"
    ]]

    tabel_kpi = Table(
        data_kpi,
        colWidths=[125, 125, 125, 125],
        rowHeights=[75]
    )

    tabel_kpi.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), colors.HexColor("#17365D")),
        ("BACKGROUND", (1, 0), (1, 0), colors.HexColor("#287A4B")),
        ("BACKGROUND", (2, 0), (2, 0), colors.HexColor("#C27A20")),
        ("BACKGROUND", (3, 0), (3, 0), colors.HexColor("#4776A8")),
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.white),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("BOX", (0, 0), (-1, -1), 1, colors.white),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))

    konten.append(tabel_kpi)
    konten.append(Spacer(1, 20))

    konten.append(Spacer(1, 20))
    
    gaya_bagian = ParagraphStyle(
        "GayaBagian",
        parent=gaya["Heading2"],
        fontSize=12,
        leading=16,
        textColor=colors.HexColor("#17365D"),
        spaceBefore=10,
        spaceAfter=5
    )

    gaya_aspek = ParagraphStyle(
        "GayaAspek",
        parent=gaya["BodyText"],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#333333"),
        spaceBefore=2,
        spaceAfter=3
    )

    # Isi laporan lainnya
    judul_bagian = [
        "RINGKASAN HASIL AUDIT",
        "HASIL PEMERIKSAAN PER ASPEK",
        "LINGKUNGAN",
        "SOSIAL",
        "TATA KELOLA",
        "RINCIAN TEMUAN DAN REKOMENDASI",
        "KESIMPULAN"
    ]

    for baris in isi.split("\n"):
        if (
            baris.strip()
            and not baris.startswith("DATA_TABEL|")
            and not baris.startswith("Nama Perusahaan:")
            and not baris.startswith("Nama Dokumen:")
            and not baris.startswith("Tanggal Pemeriksaan:")
        ):
            # Memulai rincian temuan pada halaman baru
            if baris.strip().upper() == "RINCIAN TEMUAN DAN REKOMENDASI":
                konten.append(PageBreak())

            elif baris.strip().upper() in judul_bagian:
                konten.append(
                    Paragraph(
                        escape(baris),
                        gaya_bagian
                    )
                )

            else:
                if baris.strip().startswith(
                    ("Lingkungan:", "Sosial:", "Tata Kelola:")
                ):
                    konten.append(
                        Paragraph(
                            escape(baris),
                            gaya_aspek
                        )
                    )
                else:
                    konten.append(
                        Paragraph(
                            escape(baris),
                            gaya["BodyText"]
                        )
                    )

            konten.append(Spacer(1, 4))
            
    # Mengambil identitas perusahaan dari isi laporan
    nama_perusahaan = "Tidak dicantumkan"
    tanggal_pemeriksaan = "Tidak dicantumkan"

    for baris in isi.split("\n"):
        if baris.startswith("Nama Perusahaan:"):
            nama_perusahaan = baris.split(":", 1)[1].strip()

        elif baris.startswith("Tanggal Pemeriksaan:"):
            tanggal_pemeriksaan = baris.split(":", 1)[1].strip()
    def nomor_halaman(canvas, dokumen):

        # Desain khusus untuk halaman sampul
        if dokumen.page == 1:
            desain_sampul(
                canvas,
                dokumen,
                nama_perusahaan,
                tanggal_pemeriksaan
            )
            return

        # Footer untuk halaman berikutnya
        canvas.saveState()

        canvas.setStrokeColor(colors.HexColor("#17365D"))
        canvas.setLineWidth(0.8)
        canvas.line(40, 38, 555, 38)

        canvas.setFont("Helvetica-Bold", 8)
        canvas.setFillColor(colors.HexColor("#17365D"))
        canvas.drawString(40, 25, "ESG AUDIT AI")

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)
        canvas.drawCentredString(
            297.5, 25, "Environmental • Social • Governance"
        )

        canvas.drawRightString(
            555, 25, f"Halaman {dokumen.page}"
        )

        canvas.restoreState()

    dokumen.build(
        konten,
        onFirstPage=nomor_halaman,
        onLaterPages=nomor_halaman
    )

    buffer.seek(0)
    return buffer.getvalue()

st.set_page_config(
    page_title="Sistem Audit ESG Berbasis AI",
    page_icon="🌱",
    layout="wide"
)

# Identitas aplikasi
st.sidebar.title("🌱 ESG AUDIT AI")
st.sidebar.caption("Sistem Audit Berbasis Kecerdasan Buatan")
st.sidebar.markdown("---")

# Menu navigasi
menu = st.sidebar.radio(
    "MENU NAVIGASI",
    [
        "Beranda",
        "Unggah Dokumen",
        "Audit Lingkungan",
        "Audit Sosial",
        "Audit Tata Kelola",
        "Analisis Dokumen AI",
        "Temuan Audit",
        "Laporan Audit"
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption("Versi 1.0 | Proyek Akademik")

# Halaman Beranda
if menu == "Beranda":

    st.markdown("""
        <style>
        .hero-esg {
            background: linear-gradient(135deg, #17365D, #287A4B);
            padding: 35px 30px;
            border-radius: 18px;
            color: white;
            margin-bottom: 25px;
        }

        .hero-esg h1 {
            color: white;
            font-size: 34px;
            margin-bottom: 10px;
        }

        .hero-esg p {
            color: #E8F0EA;
            font-size: 16px;
            margin-bottom: 0;
        }

        .kartu-esg {
            background: white;
            border: 1px solid #E0E6ED;
            border-radius: 15px;
            padding: 22px 18px;
            min-height: 175px;
            box-shadow: 0px 3px 10px rgba(0,0,0,0.05);
        }

        .kartu-esg h3 {
            color: #17365D;
            font-size: 18px;
        }

        .kartu-esg p {
            color: #555555;
            font-size: 14px;
        }

        .label-esg {
            color: #287A4B;
            font-size: 12px;
            font-weight: bold;
            letter-spacing: 1px;
        }
        </style>
    """, unsafe_allow_html=True)

    st.markdown("""
        <div class="hero-esg">
            <div style="font-size:14px; letter-spacing:2px;">
                ESG AUDIT AI
            </div>
            <h1>Sistem Audit Berbasis Kecerdasan Buatan</h1>
            <p>
                Platform analisis dokumen perusahaan untuk
                membantu pemeriksaan aspek Environmental,
                Social, dan Governance.
            </p>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("### Mengenal Aspek Pemeriksaan ESG")

    kolom1, kolom2, kolom3 = st.columns(3)

    with kolom1:
        st.markdown("""
            <div class="kartu-esg">
                <div style="font-size:35px;">🌱</div>
                <div class="label-esg">ENVIRONMENTAL</div>
                <h3>Audit Lingkungan</h3>
                <p>
                    Analisis indikator lingkungan terkait
                    pengelolaan sumber daya dan dampak lingkungan.
                </p>
            </div>
        """, unsafe_allow_html=True)

    with kolom2:
        st.markdown("""
            <div class="kartu-esg">
                <div style="font-size:35px;">👥</div>
                <div class="label-esg">SOCIAL</div>
                <h3>Audit Sosial</h3>
                <p>
                    Analisis indikator sosial terkait tenaga kerja,
                    masyarakat, dan tanggung jawab sosial.
                </p>
            </div>
        """, unsafe_allow_html=True)

    with kolom3:
        st.markdown("""
            <div class="kartu-esg">
                <div style="font-size:35px;">🏢</div>
                <div class="label-esg">GOVERNANCE</div>
                <h3>Audit Tata Kelola</h3>
                <p>
                    Analisis indikator tata kelola, transparansi,
                    kepatuhan, dan manajemen risiko.
                </p>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("### Alur Penggunaan Aplikasi")

    st.markdown("""
    **01 — Unggah Dokumen**  
    Masukkan dokumen perusahaan dalam format PDF.

    **02 — Analisis ESG**  
    Lakukan pemeriksaan pada aspek lingkungan,
    sosial, dan tata kelola.

    **03 — Analisis Dokumen AI**  
    Lihat hasil analisis indikator berdasarkan isi dokumen.

    **04 — Temuan Audit**  
    Tinjau hasil pemeriksaan dan rekomendasi.

    **05 — Laporan Audit**  
    Unduh hasil pemeriksaan dalam bentuk laporan PDF.
    """)

    st.info(
        "Gunakan menu navigasi di sebelah kiri untuk "
        "memulai pemeriksaan dokumen perusahaan."
    )

# Halaman lainnya

elif menu == "Unggah Dokumen":
    st.title("📂 Unggah Dokumen Perusahaan")

    st.write(
        "Unggah laporan tahunan atau laporan keberlanjutan "
        "perusahaan dalam format PDF."
    )

    dokumen = st.file_uploader(
        "Pilih dokumen perusahaan (PDF)",
        type=["pdf"]
    )

    if dokumen is not None:
        st.success("Dokumen berhasil diunggah!")
        st.write("Nama dokumen:", dokumen.name)

        try:
            pembaca = PdfReader(dokumen)

            st.write("Jumlah halaman:", len(pembaca.pages))

            teks_pdf = ""

            for nomor, halaman in enumerate(pembaca.pages, start=1):
                teks = halaman.extract_text() or ""
                teks_pdf += f"\n--- HALAMAN {nomor} ---\n"
                teks_pdf += teks
                
            st.session_state["teks_pdf"] = teks_pdf
        
            if teks_pdf.strip():
                st.subheader("Isi Dokumen PDF")

                if st.button("📄 Lihat Isi Dokumen"):
                    st.text_area(
                        "Teks yang berhasil dibaca",
                        teks_pdf,
                        height=400
                    )
            else:
                st.warning(
                    "Teks tidak ditemukan. PDF mungkin berupa hasil scan."
                )


        except Exception as e:
            st.error(f"Dokumen gagal dibaca: {e}")

elif menu == "Audit Lingkungan":
    st.title("🌳 Audit Lingkungan")
    st.write("Pemeriksaan informasi lingkungan berdasarkan dokumen perusahaan.")

    teks = st.session_state["teks_pdf"].lower()

    indikator = {
        "Emisi dan Gas Rumah Kaca": ["emisi", "gas rumah kaca", "karbon"],
        "Penggunaan Energi": ["energi", "listrik", "bahan bakar"],
        "Pengelolaan Air": ["air", "limbah cair", "penggunaan air"],
        "Pengelolaan Limbah": ["limbah", "sampah", "daur ulang"],
        "Keanekaragaman Hayati": ["keanekaragaman hayati", "deforestasi", "konservasi"]
    }

    if not teks:
        st.warning("Silakan unggah dokumen PDF terlebih dahulu.")
    else:
        for nama, kata_kunci in indikator.items():
            ditemukan = any(kata in teks for kata in kata_kunci)

            if ditemukan:
                st.success(f"{nama}: Informasi ditemukan")
            else:
                st.warning(f"{nama}: Informasi tidak ditemukan")

elif menu == "Audit Sosial":
    st.title("👥 Audit Sosial")
    st.write("Pemeriksaan informasi sosial berdasarkan dokumen perusahaan.")

    teks = st.session_state["teks_pdf"].lower()

    indikator = {
        "Ketenagakerjaan": ["karyawan", "tenaga kerja", "pekerja"],
        "Keselamatan dan Kesehatan Kerja (K3)": ["keselamatan kerja", "kesehatan kerja", "k3"],
        "Pelatihan dan Pengembangan": ["pelatihan", "pengembangan kompetensi"],
        "Hak Asasi Manusia": ["hak asasi manusia", "ham", "hak pekerja"],
        "Masyarakat": ["masyarakat", "pemberdayaan masyarakat", "program sosial"],
        "Kesetaraan dan Keberagaman": ["kesetaraan", "keberagaman", "diskriminasi"]
    }

    if not teks:
        st.warning("Silakan unggah dokumen PDF terlebih dahulu.")
    else:
        for nama, kata_kunci in indikator.items():
            ditemukan = any(kata in teks for kata in kata_kunci)

            if ditemukan:
                st.success(f"{nama}: Informasi ditemukan")
            else:
                st.warning(f"{nama}: Informasi tidak ditemukan")

elif menu == "Audit Tata Kelola":
    st.title("🏢 Audit Tata Kelola")
    st.write("Pemeriksaan informasi tata kelola berdasarkan dokumen perusahaan.")

    teks = st.session_state["teks_pdf"].lower()

    indikator = {
        "Struktur Tata Kelola": ["direksi", "dewan komisaris", "komisaris"],
        "Etika Bisnis": ["kode etik", "etika bisnis", "perilaku bisnis"],
        "Anti Korupsi": ["anti korupsi", "antikorupsi", "gratifikasi"],
        "Manajemen Risiko": ["manajemen risiko", "pengelolaan risiko"],
        "Kepatuhan": ["kepatuhan", "peraturan", "regulasi"],
        "Transparansi": ["transparansi", "keterbukaan informasi"],
        "Komite Audit": ["komite audit", "audit internal"]
    }

    if not teks:
        st.warning("Silakan unggah dokumen PDF terlebih dahulu.")
    else:
        for nama, kata_kunci in indikator.items():
            ditemukan = any(kata in teks for kata in kata_kunci)

            if ditemukan:
                st.success(f"{nama}: Informasi ditemukan")
            else:
                st.warning(f"{nama}: Informasi tidak ditemukan")

elif menu == "Analisis Dokumen AI":
    st.title("🤖 Analisis Dokumen ESG")
    st.write("Ringkasan pemeriksaan dokumen berdasarkan aspek ESG.")

    teks = st.session_state["teks_pdf"].lower()

    indikator_esg = {
        "Environmental": {
            "Emisi dan Gas Rumah Kaca": ["emisi", "gas rumah kaca", "karbon"],
            "Penggunaan Energi": ["energi", "listrik", "bahan bakar"],
            "Pengelolaan Air": ["air", "limbah cair", "penggunaan air"],
            "Pengelolaan Limbah": ["limbah", "sampah", "daur ulang"],
            "Keanekaragaman Hayati": ["keanekaragaman hayati", "deforestasi", "konservasi"]
        },
        "Social": {
            "Ketenagakerjaan": ["karyawan", "tenaga kerja", "pekerja"],
            "Keselamatan dan Kesehatan Kerja": ["keselamatan kerja", "kesehatan kerja", "k3"],
            "Pelatihan dan Pengembangan": ["pelatihan", "pengembangan kompetensi"],
            "Hak Asasi Manusia": ["hak asasi manusia", "ham", "hak pekerja"],
            "Masyarakat": ["masyarakat", "pemberdayaan masyarakat", "program sosial"],
            "Kesetaraan dan Keberagaman": ["kesetaraan", "keberagaman", "diskriminasi"]
        },
        "Governance": {
            "Struktur Tata Kelola": ["direksi", "dewan komisaris", "komisaris"],
            "Etika Bisnis": ["kode etik", "etika bisnis", "perilaku bisnis"],
            "Anti Korupsi": ["anti korupsi", "antikorupsi", "gratifikasi"],
            "Manajemen Risiko": ["manajemen risiko", "pengelolaan risiko"],
            "Kepatuhan": ["kepatuhan", "peraturan", "regulasi"],
            "Transparansi": ["transparansi", "keterbukaan informasi"],
            "Komite Audit": ["komite audit", "audit internal"]
        }
    }

    if not teks:
        st.warning("Silakan unggah dokumen PDF terlebih dahulu.")
    else:
        total = 0
        ditemukan_total = 0

        for aspek, daftar in indikator_esg.items():
            st.subheader(aspek)

            for nama, kata_kunci in daftar.items():
                total += 1
                ditemukan = any(kata in teks for kata in kata_kunci)

                if ditemukan:
                    ditemukan_total += 1
                    st.success(f"{nama}: Informasi ditemukan")
                else:
                    st.warning(f"{nama}: Informasi tidak ditemukan")

        persentase = (ditemukan_total / total) * 100

        st.divider()
        st.subheader("Ringkasan Hasil Pemeriksaan")

        kolom1, kolom2, kolom3 = st.columns(3)

        kolom1.metric("Total Indikator", total)
        kolom2.metric("Informasi Ditemukan", ditemukan_total)
        kolom3.metric("Cakupan Indikator", f"{persentase:.1f}%")

        st.info(
            "Hasil ini merupakan pemeriksaan awal berdasarkan "
            "pencocokan kata kunci dalam dokumen, bukan penilaian "
            "mutlak atas kinerja ESG perusahaan."
        )


elif menu == "Temuan Audit":
    st.title("📋 Temuan dan Rekomendasi Audit ESG")
    st.write(
        "Daftar hasil pemeriksaan dan rekomendasi "
        "perbaikan berdasarkan dokumen perusahaan."
    )

    teks = st.session_state["teks_pdf"].lower()

    indikator_esg = {
        "Environmental": {
            "Emisi dan Gas Rumah Kaca": (
                ["emisi", "gas rumah kaca", "karbon"],
                "Periksa kelengkapan data emisi dan upaya pengurangan gas rumah kaca."
            ),
            "Penggunaan Energi": (
                ["energi", "listrik", "bahan bakar"],
                "Periksa pencatatan konsumsi energi dan program efisiensi energi."
            ),
            "Pengelolaan Air": (
                ["air", "limbah cair", "penggunaan air"],
                "Periksa data penggunaan air dan pengelolaan limbah cair."
            ),
            "Pengelolaan Limbah": (
                ["limbah", "sampah", "daur ulang"],
                "Periksa prosedur pengelolaan dan pengurangan limbah."
            ),
            "Keanekaragaman Hayati": (
                ["keanekaragaman hayati", "deforestasi", "konservasi"],
                "Periksa kebijakan perlindungan lingkungan dan keanekaragaman hayati."
            )
        },
        "Social": {
            "Ketenagakerjaan": (
                ["karyawan", "tenaga kerja", "pekerja"],
                "Periksa kebijakan ketenagakerjaan dan pemenuhan hak pekerja."
            ),
            "Keselamatan dan Kesehatan Kerja": (
                ["keselamatan kerja", "kesehatan kerja", "k3"],
                "Periksa penerapan program keselamatan dan kesehatan kerja."
            ),
            "Pelatihan dan Pengembangan": (
                ["pelatihan", "pengembangan kompetensi"],
                "Periksa program pelatihan dan pengembangan kompetensi karyawan."
            ),
            "Hak Asasi Manusia": (
                ["hak asasi manusia", "ham", "hak pekerja"],
                "Periksa kebijakan perlindungan hak asasi manusia."
            ),
            "Masyarakat": (
                ["masyarakat", "pemberdayaan masyarakat", "program sosial"],
                "Periksa pelaksanaan program tanggung jawab sosial masyarakat."
            ),
            "Kesetaraan dan Keberagaman": (
                ["kesetaraan", "keberagaman", "diskriminasi"],
                "Periksa kebijakan kesetaraan dan pencegahan diskriminasi."
            )
        },
        "Governance": {
            "Struktur Tata Kelola": (
                ["direksi", "dewan komisaris", "komisaris"],
                "Periksa kelengkapan informasi struktur dan tanggung jawab tata kelola."
            ),
            "Etika Bisnis": (
                ["kode etik", "etika bisnis", "perilaku bisnis"],
                "Periksa penerapan kode etik dan kebijakan perilaku bisnis."
            ),
            "Anti Korupsi": (
                ["anti korupsi", "antikorupsi", "gratifikasi"],
                "Periksa kebijakan pencegahan korupsi dan gratifikasi."
            ),
            "Manajemen Risiko": (
                ["manajemen risiko", "pengelolaan risiko"],
                "Periksa penerapan identifikasi dan pengelolaan risiko."
            ),
            "Kepatuhan": (
                ["kepatuhan", "peraturan", "regulasi"],
                "Periksa informasi kepatuhan terhadap peraturan yang berlaku."
            ),
            "Transparansi": (
                ["transparansi", "keterbukaan informasi"],
                "Periksa keterbukaan informasi dan transparansi perusahaan."
            ),
            "Komite Audit": (
                ["komite audit", "audit internal"],
                "Periksa fungsi dan pelaksanaan pengawasan audit internal."
            )
        }
    }

    if not teks:
        st.warning("Silakan unggah dokumen PDF terlebih dahulu.")
    else:
        hasil_temuan = []

        for aspek, daftar in indikator_esg.items():
            for nama, data in daftar.items():
                kata_kunci, rekomendasi = data
                ditemukan = [
                    kata for kata in kata_kunci if kata in teks
                ]

                if ditemukan:
                    status = "Informasi ditemukan"
                    rekomendasi_hasil = (
                        "Verifikasi kecukupan bukti dan kesesuaian "
                        "informasi dengan indikator ESG."
                    )
                else:
                    status = "Informasi tidak ditemukan"
                    rekomendasi_hasil = rekomendasi

                hasil_temuan.append({
                    "Aspek ESG": aspek,
                    "Indikator": nama,
                    "Status": status,
                    "Kata Kunci": ", ".join(ditemukan) if ditemukan else "-",
                    "Rekomendasi": rekomendasi_hasil
                })

        total_temuan = len(hasil_temuan)
        perlu_diperiksa = sum(
            1 for item in hasil_temuan
            if item["Status"] == "Informasi tidak ditemukan"
        )

        kolom1, kolom2 = st.columns(2)

        kolom1.metric("Total Indikator", total_temuan)
        kolom2.metric("Perlu Pemeriksaan Lanjutan", perlu_diperiksa)

        st.subheader("Daftar Temuan dan Rekomendasi")

        for aspek in ["Environmental", "Social", "Governance"]:
            st.markdown(f"### {aspek}")

            data_aspek = [
                item for item in hasil_temuan
                if item["Aspek ESG"] == aspek
            ]

            for item in data_aspek:
                with st.expander(item["Indikator"]):
                    st.write("**Status:**", item["Status"])
                    st.write("**Kata kunci:**", item["Kata Kunci"])
                    st.write("**Rekomendasi:**", item["Rekomendasi"])

        st.info(
            "Catatan: Hasil ini merupakan indikasi awal berdasarkan "
            "pencocokan kata kunci, bukan temuan audit yang telah "
            "terverifikasi. Setiap hasil perlu diperiksa kembali "
            "oleh auditor."
        )


elif menu == "Laporan Audit":
    st.title("📑 Laporan Audit ESG")
    st.write("Ringkasan hasil pemeriksaan dokumen berdasarkan indikator ESG.")

    teks = st.session_state.get("teks_pdf", "")

    if not teks.strip():
        st.warning("Silakan unggah dokumen PDF terlebih dahulu pada menu Unggah Dokumen.")

    else:
        # Identitas pemeriksaan
        st.subheader("1. Identitas Pemeriksaan")

        nama_perusahaan = st.text_input("Nama Perusahaan")
        nama_dokumen = st.text_input("Nama Dokumen")
        tanggal = st.date_input("Tanggal Pemeriksaan")

        # Indikator ESG
        indikator_esg = {
            "Lingkungan": {
                "Emisi dan Gas Rumah Kaca": ["emisi", "gas rumah kaca", "karbon"],
                "Penggunaan Energi": ["energi", "listrik", "bahan bakar"],
                "Pengelolaan Air": ["air", "limbah cair", "penggunaan air"],
                "Pengelolaan Limbah": ["limbah", "sampah", "daur ulang"],
                "Keanekaragaman Hayati": ["keanekaragaman hayati", "deforestasi", "konservasi"]
            },
            "Sosial": {
                "Ketenagakerjaan": ["karyawan", "tenaga kerja", "pekerja"],
                "Keselamatan dan Kesehatan Kerja": ["keselamatan kerja", "kesehatan kerja", "k3"],
                "Pelatihan dan Pengembangan": ["pelatihan", "pengembangan kompetensi"],
                "Hak Asasi Manusia": ["hak asasi manusia", "ham", "hak pekerja"],
                "Masyarakat": ["masyarakat", "pemberdayaan masyarakat", "program sosial"],
                "Kesetaraan dan Keberagaman": ["kesetaraan", "keberagaman", "diskriminasi"]
            },
            "Tata Kelola": {
                "Struktur Tata Kelola": ["direksi", "dewan komisaris", "komisaris"],
                "Etika Bisnis": ["kode etik", "etika bisnis", "perilaku bisnis"],
                "Anti Korupsi": ["anti korupsi", "antikorupsi", "gratifikasi"],
                "Manajemen Risiko": ["manajemen risiko", "pengelolaan risiko"],
                "Kepatuhan": ["kepatuhan", "peraturan", "regulasi"],
                "Transparansi": ["transparansi", "keterbukaan informasi"],
                "Komite Audit": ["komite audit", "audit internal"]
            }
        }

        # Pemeriksaan indikator
        hasil = {}
        total = 0
        ditemukan = 0

        for aspek, indikator in indikator_esg.items():
            hasil[aspek] = {}

            for nama, kata_kunci in indikator.items():
                total += 1

                status = any(
                    kata.lower() in teks.lower()
                    for kata in kata_kunci
                )

                hasil[aspek][nama] = status

                if status:
                    ditemukan += 1

        belum = total - ditemukan
        cakupan = (ditemukan / total) * 100

        # Ringkasan audit
        st.divider()
        st.subheader("2. Ringkasan Hasil Audit")

        kolom1, kolom2, kolom3 = st.columns(3)

        kolom1.metric("Total Indikator", total)
        kolom2.metric("Terdeteksi", ditemukan)
        kolom3.metric("Belum Terdeteksi", belum)

        st.progress(cakupan / 100)
        st.write(f"**Cakupan informasi ESG: {cakupan:.1f}%**")

        # Hasil per aspek
        st.divider()
        st.subheader("3. Hasil Pemeriksaan per Aspek")

        ringkasan = []

        for aspek, indikator in hasil.items():
            jumlah = len(indikator)
            jumlah_ada = sum(indikator.values())

            ringkasan.append({
                "Aspek": aspek,
                "Total Indikator": jumlah,
                "Terdeteksi": jumlah_ada,
                "Belum Terdeteksi": jumlah - jumlah_ada
            })

        st.dataframe(ringkasan, use_container_width=True, hide_index=True)

        # Rincian temuan
        st.divider()
        st.subheader("4. Temuan dan Rekomendasi")

        for aspek, indikator in hasil.items():
            with st.expander(f"Hasil Pemeriksaan {aspek}"):
                for nama, status in indikator.items():
                    if status:
                        st.write(f"✅ **{nama}** — Kata kunci terdeteksi.")
                    else:
                        st.write(f"⚠️ **{nama}** — Informasi belum terdeteksi.")
                        st.caption(
                            "Rekomendasi: Periksa kembali dokumen dan "
                            "lengkapi informasi serta bukti pendukung terkait indikator ini."
                        )

        # Kesimpulan
        st.divider()
        st.subheader("5. Kesimpulan Audit")

        st.write(
            f"Berdasarkan pemeriksaan awal terhadap dokumen, "
            f"ditemukan {ditemukan} dari {total} indikator ESG "
            f"dengan cakupan informasi sebesar {cakupan:.1f}%. "
            f"Terdapat {belum} indikator yang belum terdeteksi "
            f"dan perlu ditinjau lebih lanjut."
        )

        st.info(
            "Catatan: Hasil ini merupakan pemeriksaan awal berbasis "
            "pencocokan kata kunci, bukan kesimpulan audit atau verifikasi "
            "kepatuhan ESG secara menyeluruh."
        )

        # Membuat laporan PDF
        st.divider()
        st.subheader("6. Unduh Laporan")

        if st.button("📄 Buat Laporan PDF", type="primary"):
            if not nama_perusahaan.strip():
                st.error("Silakan isi nama perusahaan terlebih dahulu.")
            elif not nama_dokumen.strip():
                st.error("Silakan isi nama dokumen terlebih dahulu.")
            else:
               
                isi_laporan = [
                    f"Nama Perusahaan: {nama_perusahaan}",
                    f"Nama Dokumen: {nama_dokumen}",
                    f"Tanggal Pemeriksaan: {tanggal}",
                    "",
                    "RINGKASAN HASIL AUDIT",
                    f"Total indikator: {total}",
                    f"Indikator terdeteksi: {ditemukan}",
                    f"Indikator belum terdeteksi: {belum}",
                    f"Cakupan informasi ESG: {cakupan:.1f}%",
                    "",
                    "HASIL PEMERIKSAAN PER ASPEK"
                ]

                for aspek, indikator in hasil.items():
                    jumlah = len(indikator)
                    jumlah_ada = sum(indikator.values())
                    jumlah_belum = jumlah - jumlah_ada

                    isi_laporan.append(
                        f"DATA_TABEL|{aspek}|{jumlah}|{jumlah_ada}|{jumlah_belum}"
                    )

                    isi_laporan.append(
                        f"{aspek}: {jumlah_ada} dari {jumlah} indikator terdeteksi, "
                        f"sedangkan {jumlah_belum} indikator belum terdeteksi."
                    )

                isi_laporan.extend([
                    "",
                    "RINCIAN TEMUAN DAN REKOMENDASI"
                ])

                for aspek, indikator in hasil.items():
                    isi_laporan.append(aspek.upper())

                    for nama, status in indikator.items():
                        if status:
                            isi_laporan.append(
                                f"{nama}: Kata kunci terdeteksi."
                            )
                        else:
                            isi_laporan.append(
                                f"{nama}: Belum terdeteksi. "
                                "Rekomendasi: Lengkapi informasi dan bukti pendukung."
                            )

                isi_laporan.extend([
                    "",
                    "KESIMPULAN",
                    f"Ditemukan {ditemukan} dari {total} indikator ESG "
                    f"dengan cakupan {cakupan:.1f}%.",
                    "",
                    "Catatan: Pemeriksaan awal berbasis pencocokan kata kunci "
                    "dan bukan verifikasi kepatuhan ESG secara menyeluruh."
                ])

                pdf = buat_pdf_laporan(
                    "LAPORAN HASIL AUDIT ESG",
                    "\n".join(isi_laporan)
                )


                st.download_button(
    label="⬇️ Unduh Laporan Audit PDF",
    data=pdf,
    file_name="Laporan_Audit_ESG.pdf",
    mime="application/pdf",
    key="download_laporan_esg"
)
