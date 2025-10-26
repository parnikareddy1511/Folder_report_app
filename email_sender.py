import smtplib, json, os
from email.message import EmailMessage

def load_config():
    with open("config.json", "r") as f:
        return json.load(f)

def send_pdf_report(pdf_path, recipients):
    config = load_config()

    msg = EmailMessage()
    msg["Subject"] = "Report"
    msg["From"] = config["sender_email"]
    msg["To"] = ", ".join(recipients)
    msg.set_content("Please find the attached PDF report.")

    with open(pdf_path, "rb") as f:
        pdf_data = f.read()
        msg.add_attachment(pdf_data, maintype="application", subtype="pdf", filename=os.path.basename(pdf_path))

    with smtplib.SMTP(config["smtp_server"], config["smtp_port"]) as server:
        server.starttls()
        server.login(config["sender_email"], config["sender_password"])
        server.send_message(msg)