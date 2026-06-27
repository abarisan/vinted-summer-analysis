import pandas as pd
import numpy as np
import sys
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from fpdf import FPDF
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")

# ─────────────────────────────────────────────────────────────
# CONFIG — fill in to enable email sending
# ─────────────────────────────────────────────────────────────
EMAIL_SENDER   = "sooriyakumar.abarisan@gmail.com"
EMAIL_PASSWORD = ""          # App password Gmail (16 chars)
EMAIL_RECEIVER = "sooriyakumar.abarisan@gmail.com"
SEND_EMAIL     = False       # set True once password is filled

SEP  = "=" * 65
SEP2 = "-" * 65

# ── Load ──────────────────────────────────────────────────────
df = pd.read_csv("vinted_summer_bestsellers.csv")

# ── Compute all stats ─────────────────────────────────────────
sell_through   = df["sold"].mean() * 100
avg_price_sold = df[df["sold"]]["price_eur"].mean()
avg_discount   = df["discount_pct"].mean()

cat = (
    df.groupby("category")
    .agg(
        listings=("listing_id", "count"),
        sold=("sold", "sum"),
        sell_through_pct=("sold", lambda x: round(x.mean() * 100, 1)),
        avg_price=("price_eur", "mean"),
        avg_likes=("likes", "mean"),
    )
    .sort_values("sell_through_pct", ascending=False)
    .round(2)
)

brand = (
    df.groupby("brand")
    .agg(
        listings=("listing_id", "count"),
        sell_through_pct=("sold", lambda x: round(x.mean() * 100, 1)),
        avg_price=("price_eur", "mean"),
        avg_likes=("likes", "mean"),
        total_likes=("likes", "sum"),
    )
    .sort_values("sell_through_pct", ascending=False)
    .round(2)
)

cond_order = ["New with tags", "Like new", "Good", "Satisfactory"]
cond = (
    df.groupby("condition")
    .agg(
        listings=("listing_id", "count"),
        sell_through_pct=("sold", lambda x: round(x.mean() * 100, 1)),
        avg_price=("price_eur", "mean"),
        avg_likes=("likes", "mean"),
    )
    .reindex(cond_order)
    .round(2)
)

bins   = [0, 10, 20, 35, 100]
labels = ["Micro (<10 EUR)", "Low (10-20 EUR)", "Mid (20-35 EUR)", "High (35+ EUR)"]
df["price_segment"] = pd.cut(df["price_eur"], bins=bins, labels=labels)
seg = (
    df.groupby("price_segment", observed=True)
    .agg(
        listings=("listing_id", "count"),
        sell_through_pct=("sold", lambda x: round(x.mean() * 100, 1)),
        avg_likes=("likes", "mean"),
    )
    .round(2)
)

size_order = ["XS", "S", "M", "L", "XL"]
size = (
    df.groupby("size")
    .agg(
        listings=("listing_id", "count"),
        sell_through_pct=("sold", lambda x: round(x.mean() * 100, 1)),
        avg_likes=("likes", "mean"),
    )
    .reindex(size_order)
    .round(2)
)

color = (
    df.groupby("color")
    .agg(
        listings=("listing_id", "count"),
        sell_through_pct=("sold", lambda x: round(x.mean() * 100, 1)),
        avg_likes=("likes", "mean"),
    )
    .sort_values("avg_likes", ascending=False)
    .round(2)
)

disc_bins   = [0, 20, 40, 60, 100]
disc_labels = ["Low (<20%)", "Mid (20-40%)", "High (40-60%)", "Deep (60%+)"]
df["discount_bucket"] = pd.cut(df["discount_pct"], bins=disc_bins, labels=disc_labels)
disc = (
    df.groupby("discount_bucket", observed=True)
    .agg(
        listings=("listing_id", "count"),
        sell_through_pct=("sold", lambda x: round(x.mean() * 100, 1)),
        avg_likes=("likes", "mean"),
    )
    .round(2)
)

country = (
    df.groupby("seller_country")
    .agg(
        listings=("listing_id", "count"),
        sell_through_pct=("sold", lambda x: round(x.mean() * 100, 1)),
        avg_price=("price_eur", "mean"),
    )
    .sort_values("sell_through_pct", ascending=False)
    .round(2)
)

top10_liked = (
    df[["title", "brand", "category", "size", "condition", "price_eur", "likes", "sold"]]
    .sort_values("likes", ascending=False)
    .head(10)
    .reset_index(drop=True)
)
top10_liked.index += 1

best_cat   = cat["sell_through_pct"].idxmax()
best_brand = brand["sell_through_pct"].idxmax()
best_cond  = cond["sell_through_pct"].idxmax()
best_color = color["avg_likes"].idxmax()
best_size  = size["sell_through_pct"].idxmax()
best_seg   = seg["sell_through_pct"].idxmax()
best_disc  = disc["sell_through_pct"].idxmax()

# ── Print to console ──────────────────────────────────────────
print(SEP)
print("  VINTED SUMMER CLOTHES -- BESTSELLER ANALYSIS")
print(f"  Sample: {len(df)} listings   |   Date: {datetime.today().strftime('%Y-%m-%d')}")
print(SEP)

print(f"\n[OVERVIEW]\n  Sell-through rate : {sell_through:.1f}%")
print(f"  Avg price (sold)  : {avg_price_sold:.2f} EUR")
print(f"  Avg discount      : {avg_discount:.1f}%")

print("\n[SELL-THROUGH BY CATEGORY]")
print(cat.to_string())
print("\n[BRAND PERFORMANCE]")
print(brand.to_string())
print("\n[CONDITION ANALYSIS]")
print(cond.to_string())
print("\n[PRICE SEGMENTS]")
print(seg.to_string())
print("\n[SIZE DEMAND]")
print(size.to_string())
print("\n[COLOR TRENDS]")
print(color.to_string())
print("\n[DISCOUNT IMPACT]")
print(disc.to_string())
print("\n[TOP SELLER COUNTRIES]")
print(country.to_string())
print("\n[TOP 10 MOST LIKED LISTINGS]")
print(top10_liked.to_string())

print(f"\n{SEP}\n  KEY INSIGHTS\n{SEP}")
print(f"  Best category    : {best_cat}")
print(f"  Best brand       : {best_brand}")
print(f"  Best condition   : {best_cond}")
print(f"  Best color       : {best_color}")
print(f"  Best size        : {best_size}")
print(f"  Best price range : {best_seg}")
print(f"  Best discount    : {best_disc}")
print(SEP)

# ─────────────────────────────────────────────────────────────
# PDF EXPORT
# ─────────────────────────────────────────────────────────────
def df_to_rows(dataframe, max_rows=None):
    """Convert dataframe to list of (col_headers, rows) for PDF tables."""
    d = dataframe.reset_index()
    if max_rows:
        d = d.head(max_rows)
    headers = list(d.columns)
    rows    = d.astype(str).values.tolist()
    return headers, rows


class VintedPDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 13)
        self.set_fill_color(91, 45, 153)   # Vinted purple
        self.set_text_color(255, 255, 255)
        self.cell(0, 12, "Vinted Summer Clothes - Bestseller Analysis", align="C", fill=True)
        self.set_text_color(0, 0, 0)
        self.ln(4)

    def footer(self):
        self.set_y(-12)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 8, f"Page {self.page_no()} | Generated {datetime.today().strftime('%Y-%m-%d')}", align="C")

    def section_title(self, title):
        self.set_font("Helvetica", "B", 11)
        self.set_fill_color(237, 229, 248)
        self.set_text_color(60, 0, 120)
        self.cell(0, 8, f"  {title}", fill=True)
        self.set_text_color(0, 0, 0)
        self.ln(3)

    def kv_row(self, key, value, highlight=False):
        self.set_font("Helvetica", "", 10)
        if highlight:
            self.set_fill_color(255, 248, 220)
            fill = True
        else:
            fill = False
        self.cell(80, 7, f"  {key}", border="B", fill=fill)
        self.set_font("Helvetica", "B", 10)
        self.cell(0, 7, f"  {value}", border="B", fill=fill)
        self.ln()

    def add_table(self, headers, rows, col_widths=None):
        n_cols = len(headers)
        page_w = self.w - self.l_margin - self.r_margin
        if col_widths is None:
            col_widths = [page_w / n_cols] * n_cols

        # Header row
        self.set_font("Helvetica", "B", 8)
        self.set_fill_color(91, 45, 153)
        self.set_text_color(255, 255, 255)
        for i, h in enumerate(headers):
            self.cell(col_widths[i], 7, str(h)[:18], border=1, fill=True, align="C")
        self.ln()

        # Data rows
        self.set_font("Helvetica", "", 8)
        self.set_text_color(0, 0, 0)
        for r_idx, row in enumerate(rows):
            fill_color = (245, 240, 255) if r_idx % 2 == 0 else (255, 255, 255)
            self.set_fill_color(*fill_color)
            for i, cell in enumerate(row):
                self.cell(col_widths[i], 6, str(cell)[:20], border=1,
                          fill=True, align="C")
            self.ln()
        self.ln(3)


def generate_pdf(filename="vinted_analysis_report.pdf"):
    pdf = VintedPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # ── Summary box ───────────────────────────────────────────
    pdf.section_title("OVERVIEW")
    pdf.kv_row("Sample size",         f"{len(df):,} listings")
    pdf.kv_row("Sell-through rate",   f"{sell_through:.1f}%", highlight=True)
    pdf.kv_row("Avg price (sold)",    f"{avg_price_sold:.2f} EUR")
    pdf.kv_row("Avg discount",        f"{avg_discount:.1f}% off original price")
    pdf.ln(4)

    # ── Key insights ──────────────────────────────────────────
    pdf.section_title("KEY INSIGHTS")
    pdf.kv_row("Best-selling category",  best_cat,   highlight=True)
    pdf.kv_row("Best brand (sell-thru)", best_brand, highlight=True)
    pdf.kv_row("Best condition",         best_cond)
    pdf.kv_row("Trending color",         best_color, highlight=True)
    pdf.kv_row("Most in-demand size",    best_size,  highlight=True)
    pdf.kv_row("Optimal price range",    best_seg,   highlight=True)
    pdf.kv_row("Best discount level",    best_disc)
    pdf.ln(6)

    # ── Category table ────────────────────────────────────────
    pdf.section_title("SELL-THROUGH BY CATEGORY")
    h, r = df_to_rows(cat)
    pdf.add_table(h, r, col_widths=[38, 22, 18, 32, 25, 22, 22])
    pdf.ln(2)

    # ── Brand table ───────────────────────────────────────────
    pdf.section_title("BRAND PERFORMANCE")
    h, r = df_to_rows(brand)
    pdf.add_table(h, r, col_widths=[30, 20, 30, 25, 25, 24])
    pdf.ln(2)

    # ── Condition ─────────────────────────────────────────────
    pdf.section_title("CONDITION vs SELL-THROUGH")
    h, r = df_to_rows(cond)
    pdf.add_table(h, r, col_widths=[42, 22, 32, 25, 22])
    pdf.ln(2)

    # ── Price segments ────────────────────────────────────────
    pdf.section_title("PRICE SEGMENT ANALYSIS")
    h, r = df_to_rows(seg)
    pdf.add_table(h, r, col_widths=[42, 22, 30, 25, 25])
    pdf.ln(2)

    # ── Size ──────────────────────────────────────────────────
    pdf.section_title("SIZE DEMAND")
    h, r = df_to_rows(size)
    pdf.add_table(h, r, col_widths=[20, 24, 32, 22])
    pdf.ln(2)

    # ── Color ─────────────────────────────────────────────────
    pdf.section_title("COLOR TRENDS")
    h, r = df_to_rows(color)
    pdf.add_table(h, r, col_widths=[22, 24, 32, 22])
    pdf.ln(2)

    # ── Discount ──────────────────────────────────────────────
    pdf.section_title("DISCOUNT IMPACT")
    h, r = df_to_rows(disc)
    pdf.add_table(h, r, col_widths=[36, 22, 32, 22])
    pdf.ln(2)

    # ── Country ───────────────────────────────────────────────
    pdf.section_title("TOP SELLER COUNTRIES")
    h, r = df_to_rows(country)
    pdf.add_table(h, r, col_widths=[36, 22, 30, 25])
    pdf.ln(2)

    # ── Top 10 liked ──────────────────────────────────────────
    pdf.section_title("TOP 10 MOST LIKED LISTINGS")
    h, r = df_to_rows(top10_liked, max_rows=10)
    pdf.add_table(h, r, col_widths=[16, 36, 20, 18, 12, 22, 18, 14, 14])
    pdf.ln(2)

    pdf.output(filename)
    print(f"\nPDF saved: {filename}")
    return filename


# ─────────────────────────────────────────────────────────────
# EMAIL SEND
# ─────────────────────────────────────────────────────────────
def send_email(pdf_path):
    msg = MIMEMultipart()
    msg["From"]    = EMAIL_SENDER
    msg["To"]      = EMAIL_RECEIVER
    msg["Subject"] = f"Vinted Summer Analysis — {datetime.today().strftime('%Y-%m-%d')}"

    body = f"""Bonjour,

Veuillez trouver ci-joint le rapport d'analyse des meilleures ventes vetements ete sur Vinted.

RESUME :
- Echantillon     : {len(df):,} annonces
- Taux de vente   : {sell_through:.1f}%
- Meilleure cat.  : {best_cat}
- Meilleure marque: {best_brand}
- Couleur tendance: {best_color}
- Taille phare    : {best_size}
- Prix optimal    : {best_seg}

Cordialement,
Vinted Analysis Bot
"""
    msg.attach(MIMEText(body, "plain"))

    with open(pdf_path, "rb") as f:
        part = MIMEBase("application", "octet-stream")
        part.set_payload(f.read())
        encoders.encode_base64(part)
        part.add_header("Content-Disposition",
                        f"attachment; filename={os.path.basename(pdf_path)}")
        msg.attach(part)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        server.sendmail(EMAIL_SENDER, EMAIL_RECEIVER, msg.as_string())

    print(f"Email sent to {EMAIL_RECEIVER}")


# ─────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────
pdf_file = generate_pdf("vinted_analysis_report.pdf")

if SEND_EMAIL:
    if not EMAIL_PASSWORD:
        print("WARNING: EMAIL_PASSWORD is empty — skipping email send.")
    else:
        send_email(pdf_file)
else:
    print("Email: set SEND_EMAIL=True and fill EMAIL_PASSWORD to activate.")
