import os
import smtplib
from email.mime.text import MIMEText

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASS = os.getenv("SMTP_PASS")


def build_html_table(table_data):
    if not table_data:
        return "<p>No semester data available.</p>"

    headers = table_data[0].keys()

    html = """
    <table border="1" cellpadding="6" cellspacing="0"
           style="border-collapse:collapse;
                  font-family:Arial;
                  font-size:12px;
                  width:100%;">
        <thead style="background-color:#f2f2f2;">
            <tr>
    """

    for h in headers:
        html += f"<th>{h}</th>"

    html += """
            </tr>
        </thead>
        <tbody>
    """

    for row in table_data:
        html += "<tr>"
        for value in row.values():
            html += f"<td>{value}</td>"
        html += "</tr>"

    html += """
        </tbody>
    </table>
    """

    return html


def send_result_email(result):
    roll = result["roll"]
    summary = result["summary"]
    semester = result["semester"]
    table = result["table"]

    html_table = build_html_table(table)

    body = f"""
    <html>
    <body style="font-family:Arial;font-size:13px;">
        <p>Hello {roll},</p>

        <p>Please find your academic results below.</p>

        <h3>📌 Summary</h3>
        <ul>
            <li><b>Final CGPA:</b> {summary['Final CGPA']}</li>
            <li><b>Credits Obtained:</b> {summary['Credits Obtained']}</li>
            <li><b>Due Subjects:</b> {summary['Due Subjects']}</li>
        </ul>

        <h3>📘 {semester} Results</h3>

        {html_table}

        <br>
    </body>
    </html>
    """

    msg = MIMEText(body, "html")
    msg["Subject"] = "Semester Results"
    msg["From"] = SMTP_USER
    msg["To"] = f"{roll}@aec.edu.in"

    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
        server.starttls()
        server.login(SMTP_USER, SMTP_PASS)
        server.send_message(msg)
