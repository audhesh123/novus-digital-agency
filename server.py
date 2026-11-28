#!/usr/bin/env python3
"""
Novus Digital - Local Server with Interactive Email & Quote API Endpoint
Serves static website files and handles /api/send-quote submissions.
Supports direct Gmail SMTP delivery when GMAIL_APP_PASSWORD is set in .env.
"""

import http.server
import socketserver
import json
import urllib.parse
import os
import sys
import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

PORT = 8080
DIRECTORY = os.path.dirname(os.path.abspath(__file__))
LEADS_FILE = os.path.join(DIRECTORY, "leads.json")
TESTIMONIALS_FILE = os.path.join(DIRECTORY, "testimonials.json")
OUTBOX_LOG = os.path.join(DIRECTORY, "leads_outbox.log")
ENV_FILE = os.path.join(DIRECTORY, ".env")

# Helper to load .env without external dependencies
def load_env():
    env = {}
    if os.path.exists(ENV_FILE):
        try:
            with open(ENV_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        k, v = line.split("=", 1)
                        env[k.strip()] = v.strip().strip('"').strip("'")
        except Exception as e:
            print(f"Warning reading .env: {e}")
    return env

env_config = load_env()
PORT = int(os.environ.get("PORT") or env_config.get("PORT") or 8080)
RECIPIENT_EMAIL = env_config.get("RECIPIENT_EMAIL") or os.environ.get("RECIPIENT_EMAIL", "audhesh123@gmail.com")
SMTP_HOST = env_config.get("SMTP_HOST") or os.environ.get("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(env_config.get("SMTP_PORT") or os.environ.get("SMTP_PORT", 587))
GMAIL_USER = env_config.get("GMAIL_USER") or env_config.get("SMTP_USER") or os.environ.get("GMAIL_USER", "")
GMAIL_APP_PASSWORD = env_config.get("GMAIL_APP_PASSWORD") or env_config.get("SMTP_PASS") or os.environ.get("GMAIL_APP_PASSWORD", "")

class NovusRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    def do_GET(self):
        parsed_url = urllib.parse.urlparse(self.path)
        if parsed_url.path == "/api/testimonials":
            self.handle_get_testimonials()
            return
        if parsed_url.path == "/api/leads":
            self.handle_get_leads()
            return

        # Support clean extension-less URLs (e.g. /services -> /services.html)
        clean_path = parsed_url.path.strip("/")
        if clean_path:
            target_html = os.path.join(DIRECTORY, f"{clean_path}.html")
            if os.path.isfile(target_html):
                self.path = f"/{clean_path}.html"
                if parsed_url.query:
                    self.path += f"?{parsed_url.query}"
        return super().do_GET()

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def do_OPTIONS(self):
        # Enable CORS for local testing
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Requested-With, Authorization, X-Admin-Password")
        self.end_headers()

    def do_POST(self):
        parsed_url = urllib.parse.urlparse(self.path)
        if parsed_url.path in ["/api/send-quote", "/api/quote", "/send-email"]:
            self.handle_quote_submission()
        elif parsed_url.path == "/api/testimonials":
            self.handle_add_testimonial()
        elif parsed_url.path in ["/api/testimonials/delete", "/api/delete-testimonial"]:
            self.handle_delete_testimonial()
        else:
            self.send_error(404, "Endpoint Not Found")

    def do_DELETE(self):
        parsed_url = urllib.parse.urlparse(self.path)
        if parsed_url.path.startswith("/api/testimonials"):
            self.handle_delete_testimonial()
        else:
            self.send_error(404, "Endpoint Not Found")

    def handle_quote_submission(self):
        # Refresh env in case .env was added/updated while running
        current_env = load_env()
        recipient = current_env.get("RECIPIENT_EMAIL", RECIPIENT_EMAIL)
        smtp_user = current_env.get("GMAIL_USER") or current_env.get("SMTP_USER", GMAIL_USER)
        smtp_pass = current_env.get("GMAIL_APP_PASSWORD") or current_env.get("SMTP_PASS", GMAIL_APP_PASSWORD)
        smtp_host = current_env.get("SMTP_HOST", SMTP_HOST)
        smtp_port = int(current_env.get("SMTP_PORT", SMTP_PORT))

        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length)

        # Parse data (JSON or Form URL-encoded)
        data = {}
        content_type = self.headers.get("Content-Type", "")
        if "application/json" in content_type:
            try:
                data = json.loads(body.decode("utf-8"))
            except Exception:
                self.send_json_response(False, "Invalid JSON data received", 400)
                return
        else:
            parsed = urllib.parse.parse_qs(body.decode("utf-8", errors="replace"))
            for key, val in parsed.items():
                data[key] = val[0] if len(val) == 1 else val

        # Extract Fields
        full_name = data.get("full_name") or data.get("fullName") or "Anonymous"
        email_address = data.get("email_address") or data.get("emailAddress") or data.get("email") or ""
        company = data.get("company_name") or data.get("companyName") or "N/A"
        phone = data.get("phone_number") or data.get("phoneNumber") or "N/A"
        service = data.get("service_type") or data.get("serviceType") or "General Inquiry"
        budget = data.get("budget_range") or data.get("budgetRange") or "Flexible"
        timeline = data.get("timeline") or "Within 1 month"
        contact_method = data.get("contact_method") or data.get("contactMethod") or "Email"
        project_desc = data.get("project_description") or data.get("projectDesc") or data.get("message") or ""
        ref_code = data.get("ref_code") or f"NV-{datetime.datetime.now().strftime('%H%M%S')}"

        # Validation
        if not full_name or not email_address or "@" not in email_address:
            self.send_json_response(False, "Please provide a valid name and email address.", 400)
            return

        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        lead_record = {
            "timestamp": timestamp,
            "ref_code": ref_code,
            "full_name": full_name,
            "email_address": email_address,
            "company_name": company,
            "phone_number": phone,
            "service_type": service,
            "budget_range": budget,
            "timeline": timeline,
            "contact_method": contact_method,
            "project_description": project_desc,
            "recipient": recipient,
            "status": "SENT"
        }

        # 1. Save to leads.json
        leads_list = []
        if os.path.exists(LEADS_FILE):
            try:
                with open(LEADS_FILE, "r", encoding="utf-8") as f:
                    leads_list = json.load(f)
            except Exception:
                leads_list = []
        leads_list.append(lead_record)
        with open(LEADS_FILE, "w", encoding="utf-8") as f:
            json.dump(leads_list, f, indent=2)

        # 2. Append formatted email to outbox log
        email_log_entry = f"""
================================================================================
NEW CLIENT INQUIRY: {full_name}
================================================================================
DATE & TIME:        {timestamp}
REFERENCE CODE:     #{ref_code}

CLIENT CONTACT DETAILS:
--------------------------------------------------------------------------------
• Full Name:        {full_name}
• Email Address:    {email_address}
• Phone / WhatsApp: {phone}
• Company / Brand:  {company}

PROJECT SPECIFICATIONS:
--------------------------------------------------------------------------------
• Service Needed:   {service}
• Estimated Budget: {budget}
• Target Timeline:  {timeline}
• Preferred Contact:{contact_method}

PROJECT DESCRIPTION & REQUIREMENTS:
--------------------------------------------------------------------------------
{project_desc}
================================================================================
"""
        with open(OUTBOX_LOG, "a", encoding="utf-8") as f:
            f.write(email_log_entry)

        print(f"\n[NEW QUOTE SUBMISSION] From: {full_name} <{email_address}> | Service: '{service}'")
        print(f"[STORED LOCALLY] Saved to {LEADS_FILE} and {OUTBOX_LOG}")

        # 3. Real Internet SMTP Email Delivery (Gmail / Custom SMTP)
        smtp_sent = False
        smtp_message = ""
        if smtp_user and smtp_pass:
            try:
                print(f"[SMTP DISPATCH] Connecting to {smtp_host}:{smtp_port} as {smtp_user}...")
                company_label = f" ({company})" if company and company != "N/A" else ""
                
                msg = MIMEMultipart("alternative")
                msg["Subject"] = f"New Project Inquiry: {full_name}{company_label} — {service} [#{ref_code}]"
                msg["From"] = f"Novus Digital <{smtp_user}>"
                msg["To"] = recipient
                msg["Reply-To"] = f"{full_name} <{email_address}>"

                # Text fallback
                text_part = MIMEText(email_log_entry, "plain", "utf-8")
                msg.attach(text_part)

                # Modern Executive HTML Email
                html_body = f"""
                <!DOCTYPE html>
                <html>
                <head>
                  <meta charset="utf-8">
                  <meta name="viewport" content="width=device-width, initial-scale=1.0">
                  <title>New Project Inquiry from {full_name}</title>
                </head>
                <body style="margin: 0; padding: 24px; background-color: #0b1120; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; color: #f8fafc; line-height: 1.6;">
                  <div style="max-width: 620px; margin: 0 auto; background: #131d33; border: 1px solid #1e293b; border-radius: 14px; overflow: hidden; box-shadow: 0 15px 35px rgba(0,0,0,0.6);">
                    
                    <!-- Top Header Banner -->
                    <div style="background: linear-gradient(135deg, #2563eb 0%, #38bdf8 100%); padding: 24px 28px; text-align: left;">
                      <div style="font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.1em; color: rgba(255, 255, 255, 0.85); margin-bottom: 6px;">
                        ⚡ NEW CLIENT INQUIRY &bull; #{ref_code}
                      </div>
                      <h1 style="margin: 0; color: #ffffff; font-size: 24px; font-weight: 800; line-height: 1.2;">
                        {full_name}
                      </h1>
                      <p style="margin: 6px 0 0 0; color: #e0f2fe; font-size: 14px; font-weight: 500;">
                        {company if company != 'N/A' else 'Prospective Client'} &bull; {service}
                      </p>
                    </div>

                    <!-- Body Container -->
                    <div style="padding: 28px;">

                      <!-- Client Details Box -->
                      <div style="background: rgba(15, 23, 42, 0.6); border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 10px; padding: 18px 20px; margin-bottom: 24px;">
                        <h3 style="margin: 0 0 14px 0; font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: #38bdf8;">
                          👤 Client Contact Information
                        </h3>
                        <table style="width: 100%; border-collapse: collapse; font-size: 14px;">
                          <tr>
                            <td style="padding: 6px 0; color: #94a3b8; width: 140px; font-weight: 500;">Client Name:</td>
                            <td style="padding: 6px 0; color: #ffffff; font-weight: 700; font-size: 15px;">{full_name}</td>
                          </tr>
                          <tr>
                            <td style="padding: 6px 0; color: #94a3b8; font-weight: 500;">Email Address:</td>
                            <td style="padding: 6px 0;">
                              <a href="mailto:{email_address}" style="color: #38bdf8; text-decoration: none; font-weight: 600;">{email_address}</a>
                            </td>
                          </tr>
                          <tr>
                            <td style="padding: 6px 0; color: #94a3b8; font-weight: 500;">Phone / WhatsApp:</td>
                            <td style="padding: 6px 0; color: #ffffff;">{phone}</td>
                          </tr>
                          <tr>
                            <td style="padding: 6px 0; color: #94a3b8; font-weight: 500;">Company / Brand:</td>
                            <td style="padding: 6px 0; color: #ffffff;">{company}</td>
                          </tr>
                        </table>
                      </div>

                      <!-- Project Specifications Box -->
                      <div style="background: rgba(15, 23, 42, 0.6); border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 10px; padding: 18px 20px; margin-bottom: 24px;">
                        <h3 style="margin: 0 0 14px 0; font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: #38bdf8;">
                          📋 Project Specifications
                        </h3>
                        <table style="width: 100%; border-collapse: collapse; font-size: 14px;">
                          <tr>
                            <td style="padding: 6px 0; color: #94a3b8; width: 140px; font-weight: 500;">Service Needed:</td>
                            <td style="padding: 6px 0;">
                              <span style="background: rgba(56, 189, 248, 0.15); color: #38bdf8; padding: 4px 10px; border-radius: 6px; font-weight: 600; font-size: 13px; border: 1px solid rgba(56, 189, 248, 0.3);">
                                {service}
                              </span>
                            </td>
                          </tr>
                          <tr>
                            <td style="padding: 6px 0; color: #94a3b8; font-weight: 500;">Estimated Budget:</td>
                            <td style="padding: 6px 0; color: #34d399; font-weight: 700; font-size: 15px;">{budget}</td>
                          </tr>
                          <tr>
                            <td style="padding: 6px 0; color: #94a3b8; font-weight: 500;">Desired Timeline:</td>
                            <td style="padding: 6px 0; color: #ffffff;">{timeline}</td>
                          </tr>
                          <tr>
                            <td style="padding: 6px 0; color: #94a3b8; font-weight: 500;">Preferred Contact:</td>
                            <td style="padding: 6px 0; color: #ffffff;">{contact_method}</td>
                          </tr>
                        </table>
                      </div>

                      <!-- Project Goals & Requirements Box -->
                      <div style="background: #0a0f1d; border-radius: 10px; border: 1px solid #1e293b; border-left: 4px solid #2563eb; padding: 18px 20px; margin-bottom: 28px;">
                        <h3 style="margin: 0 0 10px 0; font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: #94a3b8;">
                          🎯 Project Description &amp; Requirements
                        </h3>
                        <div style="color: #f1f5f9; font-size: 14.5px; line-height: 1.7; white-space: pre-wrap; font-family: inherit;">
{project_desc}
                        </div>
                      </div>

                      <!-- Action Buttons -->
                      <div style="text-align: center; padding-top: 5px;">
                        <a href="mailto:{email_address}?subject=Re:%20Novus%20Digital%20Quote%20Request%20-%20{urllib.parse.quote(service)}" style="display: inline-block; padding: 13px 26px; background: linear-gradient(135deg, #2563eb, #38bdf8); color: #ffffff; text-decoration: none; border-radius: 8px; font-weight: 700; font-size: 14px; box-shadow: 0 4px 15px rgba(37, 99, 235, 0.4);">
                          ✉️ Click to Reply to {full_name}
                        </a>
                      </div>

                    </div>

                    <!-- Footer -->
                    <div style="background: #0a0f1d; border-top: 1px solid #1e293b; padding: 16px 28px; font-size: 12px; color: #64748b; text-align: center;">
                      Transmitted securely to {recipient} &bull; Novus Digital Web Application &bull; {timestamp}
                    </div>

                  </div>
                </body>
                </html>
                """
                msg.attach(MIMEText(html_body, "html", "utf-8"))

                with smtplib.SMTP(smtp_host, smtp_port, timeout=15) as server:
                    server.starttls()
                    server.login(smtp_user, smtp_pass)
                    server.send_message(msg)
                
                smtp_sent = True
                smtp_message = f"Delivered live to {recipient}"
                print(f"✅ [EMAIL DELIVERED] Real email successfully sent to {recipient} via {smtp_host}!")
            except Exception as e:
                smtp_message = f"SMTP error: {str(e)}"
                print(f"❌ [SMTP ERROR] Could not deliver email via {smtp_host}: {e}")
        else:
            print(f"ℹ️ [SMTP NOTICE] Real internet delivery to {recipient} is waiting for GMAIL_APP_PASSWORD in .env.")
            print(f"   (See .env.example for 3-step setup)")

        # Return success response
        self.send_json_response(
            True,
            f"Quote request logged for {recipient}! We will get back to you within 24 hours.",
            200,
            extra={
                "recipient": recipient,
                "client_name": full_name,
                "service": service,
                "timestamp": timestamp,
                "smtp_dispatched": smtp_sent,
                "smtp_note": smtp_message or "Saved locally; configure .env for live Gmail delivery",
                "outbox_log": "leads_outbox.log"
            }
        )

    def send_json_response(self, success, message, status_code=200, extra=None):
        response_data = {
            "success": success,
            "message": message
        }
        if extra:
            response_data.update(extra)

        encoded = json.dumps(response_data).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def handle_get_testimonials(self):
        testimonials = []
        if os.path.exists(TESTIMONIALS_FILE):
            try:
                with open(TESTIMONIALS_FILE, "r", encoding="utf-8") as f:
                    testimonials = json.load(f)
            except Exception as e:
                print(f"Error reading testimonials: {e}")
        self.send_json_response(True, "Testimonials retrieved", 200, {"testimonials": testimonials})

    def handle_add_testimonial(self):
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length)
        data = {}
        try:
            data = json.loads(body.decode("utf-8"))
        except Exception:
            parsed = urllib.parse.parse_qs(body.decode("utf-8", errors="replace"))
            for k, v in parsed.items():
                data[k] = v[0] if len(v) == 1 else v

        client_name = data.get("client_name") or data.get("clientName") or ""
        role = data.get("role") or ""
        company = data.get("company") or ""
        quote = data.get("quote") or data.get("review") or data.get("message") or ""
        service_type = data.get("service_type") or data.get("serviceType") or "Website Development"
        rating = int(data.get("rating") or 5)
        avatar_initials = data.get("avatar_initials") or "".join([w[0].upper() for w in client_name.split()][:2]) or "CL"

        if not client_name or not quote:
            self.send_json_response(False, "Client name and testimonial quote are required.", 400)
            return

        testimonials = []
        if os.path.exists(TESTIMONIALS_FILE):
            try:
                with open(TESTIMONIALS_FILE, "r", encoding="utf-8") as f:
                    testimonials = json.load(f)
            except Exception:
                testimonials = []

        new_record = {
            "id": f"t-{int(datetime.datetime.now().timestamp() * 1000)}",
            "client_name": client_name.strip(),
            "role": role.strip(),
            "company": company.strip(),
            "service_type": service_type.strip(),
            "rating": rating,
            "quote": quote.strip(),
            "avatar_initials": avatar_initials.strip(),
            "date": datetime.datetime.now().strftime("%Y-%m-%d"),
            "verified": True
        }

        # Newest first
        testimonials.insert(0, new_record)
        with open(TESTIMONIALS_FILE, "w", encoding="utf-8") as f:
            json.dump(testimonials, f, indent=2)

        print(f"\n[TESTIMONIAL ADDED] From: {client_name} ({company}) - {rating} Stars")
        self.send_json_response(True, "Testimonial published successfully!", 200, {"testimonial": new_record, "testimonials": testimonials})

    def handle_delete_testimonial(self):
        parsed_url = urllib.parse.urlparse(self.path)
        query_params = urllib.parse.parse_qs(parsed_url.query)
        testimonial_id = query_params.get("id", [""])[0]

        if not testimonial_id:
            content_length = int(self.headers.get("Content-Length", 0))
            if content_length > 0:
                try:
                    body_json = json.loads(self.rfile.read(content_length).decode("utf-8"))
                    testimonial_id = body_json.get("id", "")
                except Exception:
                    pass

        if not testimonial_id:
            self.send_json_response(False, "Testimonial ID required for deletion.", 400)
            return

        testimonials = []
        if os.path.exists(TESTIMONIALS_FILE):
            try:
                with open(TESTIMONIALS_FILE, "r", encoding="utf-8") as f:
                    testimonials = json.load(f)
            except Exception:
                testimonials = []

        initial_len = len(testimonials)
        testimonials = [t for t in testimonials if str(t.get("id")) != str(testimonial_id)]

        if len(testimonials) < initial_len:
            with open(TESTIMONIALS_FILE, "w", encoding="utf-8") as f:
                json.dump(testimonials, f, indent=2)
            print(f"\n[TESTIMONIAL DELETED] ID: {testimonial_id}")
            self.send_json_response(True, "Testimonial removed successfully.", 200, {"testimonials": testimonials})
        else:
            self.send_json_response(False, "Testimonial not found.", 404)

    def handle_get_leads(self):
        leads = []
        if os.path.exists(LEADS_FILE):
            try:
                with open(LEADS_FILE, "r", encoding="utf-8") as f:
                    leads = json.load(f)
            except Exception:
                leads = []
        self.send_json_response(True, "Leads retrieved", 200, {"leads": leads})

def run():
    socketserver.TCPServer.allow_reuse_address = True
    port = PORT
    max_retries = 10
    httpd = None

    for attempt in range(max_retries):
        try:
            httpd = http.server.ThreadingHTTPServer(("", port), NovusRequestHandler)
            break
        except OSError as e:
            if e.errno == 48:  # Address already in use
                print(f"⚠️ Port {port} is busy. Trying {port + 1}...")
                port += 1
            else:
                raise e

    if not httpd:
        print(f"❌ Failed to bind to any port between {PORT} and {port}.")
        sys.exit(1)

    with httpd:
        print(f"============================================================")
        print(f"🚀 Novus Digital Modern Server running at:")
        print(f"   Website:    http://localhost:{port}")
        print(f"   Quote API:  http://localhost:{port}/api/send-quote")
        print(f"   Recipient:  {RECIPIENT_EMAIL}")
        print(f"   Outbox Log: {OUTBOX_LOG}")
        if GMAIL_APP_PASSWORD:
            print(f"   SMTP Status: ✅ Live Gmail Delivery Active ({GMAIL_USER})")
        else:
            print(f"   SMTP Status: ℹ️ Ready (Set GMAIL_APP_PASSWORD in .env to send real emails)")
        print(f"============================================================")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server...")

if __name__ == "__main__":
    run()
