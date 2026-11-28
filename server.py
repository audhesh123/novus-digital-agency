#!/usr/bin/env python3
"""
NovusDigital - Modern Web Server with Dynamic Email Notification System
Handles static website routing and automated email notifications for project proposals.
Supports live SMTP (Gmail, Hostinger, custom) with HTML/plain-text templates,
anti-injection filtering, rate limiting, and customer autoresponder confirmation.
"""

import http.server
import socketserver
import json
import urllib.parse
import os
import sys
import datetime
import smtplib
import re
import html
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formatdate, make_msgid

DIRECTORY = os.path.dirname(os.path.abspath(__file__))
LEADS_FILE = os.path.join(DIRECTORY, "leads.json")
TESTIMONIALS_FILE = os.path.join(DIRECTORY, "testimonials.json")
OUTBOX_LOG = os.path.join(DIRECTORY, "leads_outbox.log")
ENV_FILE = os.path.join(DIRECTORY, ".env")

# In-memory rate limiting tracker: { ip: [timestamp1, timestamp2, ...] }
RATE_LIMIT_STORE = {}
RATE_LIMIT_WINDOW = 600  # 10 minutes
RATE_LIMIT_MAX_REQUESTS = 10  # Maximum submissions per IP per 10 minutes

# Friendly mappings for service selection
SERVICE_MAPPING = {
    "website-development": "Website Development",
    "wordpress-development": "WordPress Development",
    "ecommerce-development": "E-commerce Website",
    "web-app-development": "Web Application Development",
    "mobile-app-development": "Mobile Application Development",
    "ui-ux-design": "UI/UX Interface Design",
    "website-redesign": "Website Redesign",
    "maintenance-support": "Maintenance & Support",
    "product-inquiry": "Digital Product Inquiry / Licensing",
    "other-consultation": "Other / General Consultation"
}

# Friendly mappings for budget selection
BUDGET_MAPPING = {
    "under-1k": "< $1,000",
    "1k-2.5k": "$1,000 – $2,500",
    "2.5k-5k": "$2,500 – $5,000",
    "5k-plus": "$5,000+"
}

# Friendly mappings for contact methods
CONTACT_METHOD_MAPPING = {
    "email": "Email",
    "phone": "Phone Call",
    "whatsapp": "WhatsApp"
}

def load_env():
    """Reads .env key-value pairs without requiring third-party libraries."""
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
DEFAULT_ADMIN_EMAIL = "audhesh123@gmail.com"

def get_config():
    """Retrieves up-to-date configuration values on demand."""
    current = load_env()
    return {
        "admin_email": current.get("RECIPIENT_EMAIL") or os.environ.get("RECIPIENT_EMAIL") or DEFAULT_ADMIN_EMAIL,
        "smtp_host": current.get("SMTP_HOST") or os.environ.get("SMTP_HOST") or "smtp.gmail.com",
        "smtp_port": int(current.get("SMTP_PORT") or os.environ.get("SMTP_PORT") or 587),
        "smtp_user": current.get("GMAIL_USER") or current.get("SMTP_USER") or os.environ.get("GMAIL_USER") or "",
        "smtp_pass": current.get("GMAIL_APP_PASSWORD") or current.get("SMTP_PASS") or os.environ.get("GMAIL_APP_PASSWORD") or ""
    }

def sanitize_header_value(value: str) -> str:
    """Strips CRLF to strictly prevent email header injection attacks."""
    if not value:
        return ""
    # Remove carriage returns and newlines, collapse consecutive whitespace
    cleaned = re.sub(r"[\r\n\t]+", " ", str(value)).strip()
    return cleaned

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")

def is_valid_email(email_str: str) -> bool:
    """Validates an email address against format and length restrictions."""
    if not email_str or len(email_str) > 254:
        return False
    return bool(EMAIL_REGEX.match(email_str.strip()))

def is_rate_limited(client_ip: str) -> bool:
    """Checks whether the client IP has exceeded the submission rate limit."""
    now = time.time()
    history = RATE_LIMIT_STORE.get(client_ip, [])
    # Filter timestamps older than the window
    history = [t for t in history if now - t < RATE_LIMIT_WINDOW]
    max_allowed = 100 if client_ip in ["127.0.0.1", "::1", "localhost"] else RATE_LIMIT_MAX_REQUESTS
    if len(history) >= max_allowed:
        RATE_LIMIT_STORE[client_ip] = history
        return True
    history.append(now)
    RATE_LIMIT_STORE[client_ip] = history
    return False

def send_smtp_email(smtp_host, smtp_port, smtp_user, smtp_pass, from_addr, to_addr, reply_to, subject, text_body, html_body):
    """
    Sends a dual-part MIME email (text fallback + rich responsive HTML).
    Returns (success: bool, detail_message: str).
    """
    if not smtp_user or not smtp_pass:
        return False, "SMTP credentials (GMAIL_USER / GMAIL_APP_PASSWORD) not configured"

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = from_addr
        msg["To"] = to_addr
        if reply_to:
            msg["Reply-To"] = reply_to
        msg["Date"] = formatdate(localtime=True)
        msg["Message-ID"] = make_msgid(domain="novusdigital.com")

        # Plain text fallback
        text_part = MIMEText(text_body, "plain", "utf-8")
        msg.attach(text_part)

        # Rich HTML body
        html_part = MIMEText(html_body, "html", "utf-8")
        msg.attach(html_part)

        # Dispatch via SMTP with STARTTLS
        with smtplib.SMTP(smtp_host, smtp_port, timeout=15) as server:
            server.ehlo()
            if server.has_extn("STARTTLS"):
                server.starttls()
                server.ehlo()
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)

        return True, f"Successfully delivered to {to_addr} via {smtp_host}"
    except Exception as e:
        return False, f"SMTP error: {str(e)}"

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

        # Clean URL rewrite (e.g. /contact -> /contact.html, /services -> /services.html)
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
        # Enable CORS for local and staging access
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
        """Processes contact form submissions with validation, templating, and dispatch."""
        client_ip = self.client_address[0] if self.client_address else "127.0.0.1"

        # 1. Rate limiting check
        if is_rate_limited(client_ip):
            self.send_json_response(
                False,
                "Too many inquiries received from your connection. Please wait a few minutes before submitting again.",
                429
            )
            return

        # 2. Parse request payload
        content_length = int(self.headers.get("Content-Length", 0))
        if content_length > 100000:  # 100 KB payload limit
            self.send_json_response(False, "Payload size exceeds maximum allowed limit.", 413)
            return

        body = self.rfile.read(content_length)
        data = {}
        content_type = self.headers.get("Content-Type", "")

        if "application/json" in content_type:
            try:
                data = json.loads(body.decode("utf-8"))
            except Exception:
                self.send_json_response(False, "Invalid JSON data received.", 400)
                return
        else:
            parsed = urllib.parse.parse_qs(body.decode("utf-8", errors="replace"))
            for key, val in parsed.items():
                data[key] = val[0] if len(val) == 1 else val

        # 3. Spam Honeypot Check
        honeypot_value = data.get("website_url_trap") or data.get("honeypot") or ""
        if honeypot_value:
            # Bot trap triggered: silently succeed without sending emails or cluttering logs
            print(f"[SPAM DETECTED] Bot trap triggered from {client_ip}. Silently discarded.")
            self.send_json_response(True, "Thank you! Your inquiry has been received.", 200)
            return

        # 4. Extract and sanitize raw input fields
        raw_full_name = data.get("full_name") or data.get("fullName") or data.get("name") or ""
        raw_email = data.get("email_address") or data.get("emailAddress") or data.get("email") or ""
        raw_company = data.get("company_name") or data.get("companyName") or data.get("company") or ""
        raw_phone = data.get("phone_number") or data.get("phoneNumber") or data.get("phone") or ""
        raw_service = data.get("service_type") or data.get("serviceType") or data.get("service") or ""
        raw_contact_method = data.get("contact_method") or data.get("contactMethod") or ""
        raw_budget = data.get("budget_range") or data.get("budgetRange") or data.get("budget") or ""
        raw_description = data.get("project_description") or data.get("projectDesc") or data.get("message") or ""

        # Header injection sanitization
        clean_full_name = sanitize_header_value(raw_full_name)
        clean_email = sanitize_header_value(raw_email).lower()
        clean_company = sanitize_header_value(raw_company)
        clean_phone = sanitize_header_value(raw_phone)
        clean_service = sanitize_header_value(raw_service)
        clean_contact_method = sanitize_header_value(raw_contact_method)
        clean_budget = sanitize_header_value(raw_budget)
        clean_description = str(raw_description).strip()

        # 5. Field Validations
        errors = {}
        if not clean_full_name or len(clean_full_name) < 2:
            errors["full_name"] = "Full Name is required and must be at least 2 characters."
        if not clean_email or not is_valid_email(clean_email):
            errors["email_address"] = "A valid Email Address is required."
        if not clean_service:
            errors["service_type"] = "Service Required must be selected."
        if not clean_description or len(clean_description) < 5:
            errors["project_description"] = "Project Description & Goals is required (min 5 characters)."

        if errors:
            self.send_json_response(
                False,
                "Please correct the errors in the form.",
                400,
                extra={"errors": errors}
            )
            return

        # 6. Apply Dynamic Placeholder Mappings & Optional Field Fallbacks
        # {{full_name}} -> clean_full_name
        # {{email}} -> clean_email
        # {{company_name}} -> Display "Not provided" if empty
        company_display = clean_company if (clean_company and clean_company.upper() != "N/A") else "Not provided"

        # {{phone_number}} -> Display "Not provided" if empty
        phone_display = clean_phone if (clean_phone and clean_phone.upper() != "N/A") else "Not provided"

        # {{service_required}} -> Map friendly label or use sanitized value
        service_display = SERVICE_MAPPING.get(clean_service.lower(), clean_service or "Website Development")

        # {{preferred_contact_method}} -> Display "Not specified" if empty
        method_mapped = CONTACT_METHOD_MAPPING.get(clean_contact_method.lower(), clean_contact_method)
        contact_method_display = method_mapped if (method_mapped and method_mapped.lower() not in ["", "not specified", "n/a"]) else "Not specified"

        # {{budget_range}} -> Map friendly label or use sanitized value
        budget_display = BUDGET_MAPPING.get(clean_budget.lower(), clean_budget if clean_budget else "Not specified")

        # {{project_description}} -> clean_description
        project_description_display = clean_description

        # Generate unique reference code and timestamp
        ref_code = f"NV-{datetime.datetime.now().strftime('%y%m%d')}-{int(time.time()) % 10000:04d}"
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cfg = get_config()
        admin_recipient = cfg["admin_email"]

        # 7. Construct Plain-Text Admin Email Body (EXACT format requested)
        admin_text_body = f"""Hello NovusDigital Team,

You have received a new project inquiry through your website.

Client Information
Full Name: {clean_full_name}
Email Address: {clean_email}
Company Name: {company_display}
Phone Number: {phone_display}
Project Information
Service Required: {service_display}
Preferred Contact Method: {contact_method_display}
Estimated Budget: {budget_display}
Project Description & Goals
{project_description_display}"""

        admin_subject = f"New Project Inquiry – {clean_full_name} | NovusDigital"

        # 8. Construct Modern Responsive HTML Admin Email Template
        # Dark navy background with blue accents matching NovusDigital branding
        # Safe HTML escaping for dynamic user inputs
        safe_full_name = html.escape(clean_full_name)
        safe_email = html.escape(clean_email)
        safe_company = html.escape(company_display)
        safe_phone = html.escape(phone_display)
        safe_service = html.escape(service_display)
        safe_contact_method = html.escape(contact_method_display)
        safe_budget = html.escape(budget_display)
        safe_description_html = html.escape(project_description_display).replace("\n", "<br>")
        safe_ref_code = html.escape(ref_code)

        phone_link_html = f'<a href="tel:{safe_phone}" style="color: #38bdf8; text-decoration: none;">{safe_phone}</a>' if phone_display != "Not provided" else f'<span style="color: #94a3b8;">{safe_phone}</span>'
        reply_mailto_url = f"mailto:{safe_email}?subject={urllib.parse.quote('Re: New Project Inquiry | NovusDigital')}&body={urllib.parse.quote(f'Hi {clean_full_name},\n\nThank you for reaching out to NovusDigital regarding your inquiry for {service_display}.\n\n')}"

        admin_html_body = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>New Project Inquiry &ndash; {safe_full_name}</title>
</head>
<body style="margin: 0; padding: 24px 12px; background-color: #0b1120; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; color: #f8fafc; line-height: 1.6;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width: 640px; margin: 0 auto; background: #131d33; border: 1px solid #1e293b; border-radius: 14px; overflow: hidden; box-shadow: 0 15px 35px rgba(0, 0, 0, 0.55);">
    <!-- Top Header Banner -->
    <tr>
      <td style="background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 50%, #38bdf8 100%); padding: 28px 32px;">
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
          <tr>
            <td>
              <div style="font-size: 11px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.12em; color: #e0f2fe; margin-bottom: 6px;">
                ⚡ NovusDigital &bull; New Project Inquiry
              </div>
              <h1 style="margin: 0; color: #ffffff; font-size: 24px; font-weight: 800; line-height: 1.25; letter-spacing: -0.01em;">
                {safe_full_name}
              </h1>
              <div style="margin-top: 6px; font-size: 13px; color: #bae6fd; font-weight: 500;">
                Ref ID: <span style="font-family: monospace; font-weight: 700; color: #ffffff;">#{safe_ref_code}</span> &bull; {timestamp}
              </div>
            </td>
          </tr>
        </table>
      </td>
    </tr>

    <!-- Body Content Area -->
    <tr>
      <td style="padding: 32px 30px;">
        <p style="margin: 0 0 24px 0; font-size: 15px; color: #cbd5e1; line-height: 1.6;">
          Hello <strong>NovusDigital Team</strong>,<br>
          You have received a new project inquiry through your website. Details are provided below:
        </p>

        <!-- Section 1: Client Information -->
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background: #0d1629; border: 1px solid #1e293b; border-radius: 10px; margin-bottom: 22px; overflow: hidden;">
          <tr>
            <td style="padding: 14px 20px; background: rgba(37, 99, 235, 0.12); border-bottom: 1px solid #1e293b;">
              <h2 style="margin: 0; font-size: 12px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.08em; color: #38bdf8;">
                👤 Client Information
              </h2>
            </td>
          </tr>
          <tr>
            <td style="padding: 18px 20px;">
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="font-size: 14px;">
                <tr>
                  <td style="padding: 6px 0; width: 140px; color: #94a3b8; font-weight: 500;">Full Name:</td>
                  <td style="padding: 6px 0; color: #ffffff; font-weight: 700;">{safe_full_name}</td>
                </tr>
                <tr>
                  <td style="padding: 6px 0; color: #94a3b8; font-weight: 500;">Email Address:</td>
                  <td style="padding: 6px 0;">
                    <a href="mailto:{safe_email}" style="color: #38bdf8; text-decoration: none; font-weight: 600;">{safe_email}</a>
                  </td>
                </tr>
                <tr>
                  <td style="padding: 6px 0; color: #94a3b8; font-weight: 500;">Company Name:</td>
                  <td style="padding: 6px 0; color: #f1f5f9;">{safe_company}</td>
                </tr>
                <tr>
                  <td style="padding: 6px 0; color: #94a3b8; font-weight: 500;">Phone Number:</td>
                  <td style="padding: 6px 0;">{phone_link_html}</td>
                </tr>
              </table>
            </td>
          </tr>
        </table>

        <!-- Section 2: Project Information -->
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background: #0d1629; border: 1px solid #1e293b; border-radius: 10px; margin-bottom: 22px; overflow: hidden;">
          <tr>
            <td style="padding: 14px 20px; background: rgba(37, 99, 235, 0.12); border-bottom: 1px solid #1e293b;">
              <h2 style="margin: 0; font-size: 12px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.08em; color: #38bdf8;">
                📋 Project Information
              </h2>
            </td>
          </tr>
          <tr>
            <td style="padding: 18px 20px;">
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="font-size: 14px;">
                <tr>
                  <td style="padding: 6px 0; width: 140px; color: #94a3b8; font-weight: 500;">Service Required:</td>
                  <td style="padding: 6px 0;">
                    <span style="background: rgba(56, 189, 248, 0.15); color: #38bdf8; border: 1px solid rgba(56, 189, 248, 0.3); padding: 4px 10px; border-radius: 6px; font-weight: 700; font-size: 13px;">
                      {safe_service}
                    </span>
                  </td>
                </tr>
                <tr>
                  <td style="padding: 6px 0; color: #94a3b8; font-weight: 500;">Preferred Contact:</td>
                  <td style="padding: 6px 0; color: #f1f5f9; font-weight: 600;">{safe_contact_method}</td>
                </tr>
                <tr>
                  <td style="padding: 6px 0; color: #94a3b8; font-weight: 500;">Estimated Budget:</td>
                  <td style="padding: 6px 0; color: #34d399; font-weight: 700; font-size: 15px;">{safe_budget}</td>
                </tr>
              </table>
            </td>
          </tr>
        </table>

        <!-- Section 3: Project Description & Goals -->
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background: #090e1a; border: 1px solid #1e293b; border-left: 4px solid #2563eb; border-radius: 10px; margin-bottom: 28px;">
          <tr>
            <td style="padding: 20px;">
              <h2 style="margin: 0 0 10px 0; font-size: 12px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.08em; color: #94a3b8;">
                🎯 Project Description &amp; Goals
              </h2>
              <div style="color: #f8fafc; font-size: 14.5px; line-height: 1.7; font-family: inherit;">
                {safe_description_html}
              </div>
            </td>
          </tr>
        </table>

        <!-- Action Call to Action Button -->
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin-top: 10px;">
          <tr>
            <td align="center">
              <a href="{reply_mailto_url}" style="display: inline-block; padding: 14px 28px; background: linear-gradient(135deg, #2563eb 0%, #38bdf8 100%); color: #ffffff; text-decoration: none; border-radius: 8px; font-weight: 700; font-size: 14px; box-shadow: 0 4px 15px rgba(37, 99, 235, 0.4);">
                ✉️ Click to Reply to {safe_full_name}
              </a>
            </td>
          </tr>
        </table>
      </td>
    </tr>

    <!-- Footer -->
    <tr>
      <td style="background: #0a0f1d; border-top: 1px solid #1e293b; padding: 18px 30px; text-align: center; font-size: 12px; color: #64748b;">
        Delivered automatically to <strong>{html.escape(admin_recipient)}</strong> &bull; NovusDigital Web Application &bull; {timestamp}
      </td>
    </tr>
  </table>
</body>
</html>"""

        # 9. Construct Customer Confirmation Autoresponder Email
        customer_subject = f"We Received Your Project Inquiry | NovusDigital"
        customer_text_body = f"""Hello {clean_full_name},

Thank you for reaching out to NovusDigital!

We have successfully received your project inquiry. Our engineering and design team is reviewing your requirements and will get back to you within 24 hours.

Summary of Your Submission:
• Reference ID: #{ref_code}
• Service Required: {service_display}
• Estimated Budget: {budget_display}
• Preferred Contact Method: {contact_method_display}
• Company: {company_display}
• Phone: {phone_display}

Project Description & Goals:
{project_description_display}

What Happens Next?
1. Our technical leads review your requirements and scope.
2. We reach out via your preferred contact method ({contact_method_display}) to schedule a consultation or share an initial proposal.

If you have additional assets or urgent questions, you can reply directly to this email or contact us at {admin_recipient}.

Best regards,
The NovusDigital Team
https://novusdigital.com"""

        customer_html_body = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>We Received Your Project Inquiry &ndash; NovusDigital</title>
</head>
<body style="margin: 0; padding: 24px 12px; background-color: #0b1120; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; color: #f8fafc; line-height: 1.6;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width: 620px; margin: 0 auto; background: #131d33; border: 1px solid #1e293b; border-radius: 14px; overflow: hidden; box-shadow: 0 15px 35px rgba(0, 0, 0, 0.55);">
    <!-- Top Header -->
    <tr>
      <td style="background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 50%, #38bdf8 100%); padding: 28px 32px;">
        <div style="font-size: 11px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.12em; color: #e0f2fe; margin-bottom: 6px;">
          NovusDigital &bull; Web &amp; Digital Engineering
        </div>
        <h1 style="margin: 0; color: #ffffff; font-size: 22px; font-weight: 800;">
          Thank You, {safe_full_name}!
        </h1>
        <div style="margin-top: 6px; font-size: 13px; color: #bae6fd;">
          We have received your project inquiry &bull; Ref <span style="font-family: monospace; font-weight: 700; color: #ffffff;">#{safe_ref_code}</span>
        </div>
      </td>
    </tr>

    <!-- Body -->
    <tr>
      <td style="padding: 30px;">
        <p style="margin: 0 0 20px 0; font-size: 15px; color: #cbd5e1; line-height: 1.6;">
          Hello {safe_full_name},<br><br>
          Thank you for reaching out to <strong>NovusDigital</strong>. We have received your project details and our engineering and design team is already reviewing them.
        </p>

        <!-- Summary Box -->
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background: #0d1629; border: 1px solid #1e293b; border-radius: 10px; margin-bottom: 22px;">
          <tr>
            <td style="padding: 14px 20px; background: rgba(37, 99, 235, 0.12); border-bottom: 1px solid #1e293b;">
              <h2 style="margin: 0; font-size: 12px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.08em; color: #38bdf8;">
                📋 Summary of Your Submission
              </h2>
            </td>
          </tr>
          <tr>
            <td style="padding: 16px 20px;">
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="font-size: 14px;">
                <tr>
                  <td style="padding: 6px 0; width: 140px; color: #94a3b8;">Service Required:</td>
                  <td style="padding: 6px 0; color: #ffffff; font-weight: 700;">{safe_service}</td>
                </tr>
                <tr>
                  <td style="padding: 6px 0; color: #94a3b8;">Estimated Budget:</td>
                  <td style="padding: 6px 0; color: #34d399; font-weight: 700;">{safe_budget}</td>
                </tr>
                <tr>
                  <td style="padding: 6px 0; color: #94a3b8;">Preferred Contact:</td>
                  <td style="padding: 6px 0; color: #f1f5f9;">{safe_contact_method}</td>
                </tr>
                <tr>
                  <td style="padding: 6px 0; color: #94a3b8;">Your Email:</td>
                  <td style="padding: 6px 0; color: #38bdf8;">{safe_email}</td>
                </tr>
              </table>
            </td>
          </tr>
        </table>

        <!-- Next Steps Box -->
        <div style="background: rgba(37, 99, 235, 0.08); border-left: 3px solid #38bdf8; border-radius: 8px; padding: 16px 20px; margin-bottom: 24px;">
          <h3 style="margin: 0 0 8px 0; font-size: 13px; font-weight: 700; color: #38bdf8;">
            ⏱️ What Happens Next?
          </h3>
          <p style="margin: 0; font-size: 13.5px; color: #94a3b8; line-height: 1.6;">
            Our team will review your project scope and contact you via <strong>{safe_contact_method}</strong> within <strong>24 hours</strong> with tailored recommendations and proposal options.
          </p>
        </div>

        <p style="margin: 0; font-size: 14px; color: #94a3b8; line-height: 1.6;">
          Have questions or need to send documents? Simply reply directly to this email or reach us at <a href="mailto:{html.escape(admin_recipient)}" style="color: #38bdf8; text-decoration: none;">{html.escape(admin_recipient)}</a>.
        </p>
      </td>
    </tr>

    <!-- Footer -->
    <tr>
      <td style="background: #0a0f1d; border-top: 1px solid #1e293b; padding: 18px 30px; text-align: center; font-size: 12px; color: #64748b;">
        NovusDigital &bull; Modern Web &amp; Application Development &bull; <a href="mailto:{html.escape(admin_recipient)}" style="color: #64748b; text-decoration: none;">{html.escape(admin_recipient)}</a>
      </td>
    </tr>
  </table>
</body>
</html>"""

        # 10. Persist Lead to leads.json
        lead_record = {
            "ref_code": ref_code,
            "timestamp": timestamp,
            "full_name": clean_full_name,
            "email_address": clean_email,
            "company_name": company_display,
            "phone_number": phone_display,
            "service_required": service_display,
            "preferred_contact_method": contact_method_display,
            "budget_range": budget_display,
            "project_description": project_description_display,
            "admin_recipient": admin_recipient,
            "ip_address": client_ip,
            "admin_email_sent": False,
            "customer_email_sent": False,
            "status": "RECEIVED"
        }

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

        # 11. Write exact Plain-Text Admin and Customer notification to leads_outbox.log
        outbox_entry = f"""
================================================================================
NEW CLIENT INQUIRY: {clean_full_name} [Ref: #{ref_code}]
================================================================================
Timestamp: {timestamp}
IP Address: {client_ip}

--- ADMIN NOTIFICATION BODY (audhesh123@gmail.com) ---
Subject: {admin_subject}

{admin_text_body}

--- CUSTOMER CONFIRMATION AUTO-RESPONDER ({clean_email}) ---
Subject: {customer_subject}

{customer_text_body}
================================================================================
"""
        with open(OUTBOX_LOG, "a", encoding="utf-8") as f:
            f.write(outbox_entry)

        print(f"\n[NEW QUOTE SUBMISSION] From: {clean_full_name} <{clean_email}> | Service: {service_display}")
        print(f"[LOCAL ARCHIVE] Recorded in {LEADS_FILE} and {OUTBOX_LOG}")

        # 12. Real SMTP Dispatch (Admin Notification & Customer Confirmation)
        admin_sent = False
        admin_error = ""
        customer_sent = False
        customer_error = ""

        from_sender = f"NovusDigital <{cfg['smtp_user']}>" if cfg["smtp_user"] else f"NovusDigital <{admin_recipient}>"
        reply_to_sender = f"{clean_full_name} <{clean_email}>"

        if cfg["smtp_user"] and cfg["smtp_pass"]:
            # Dispatch Admin Email
            print(f"[SMTP DISPATCH] Sending Admin Notification to {admin_recipient}...")
            admin_sent, admin_error = send_smtp_email(
                smtp_host=cfg["smtp_host"],
                smtp_port=cfg["smtp_port"],
                smtp_user=cfg["smtp_user"],
                smtp_pass=cfg["smtp_pass"],
                from_addr=from_sender,
                to_addr=admin_recipient,
                reply_to=reply_to_sender,
                subject=admin_subject,
                text_body=admin_text_body,
                html_body=admin_html_body
            )
            if admin_sent:
                print(f"✅ [ADMIN EMAIL DELIVERED] Successfully delivered to {admin_recipient}")
            else:
                print(f"❌ [ADMIN EMAIL FAILED] {admin_error}")

            # Dispatch Customer Confirmation Email (handled independently)
            print(f"[SMTP DISPATCH] Sending Customer Confirmation to {clean_email}...")
            customer_sent, customer_error = send_smtp_email(
                smtp_host=cfg["smtp_host"],
                smtp_port=cfg["smtp_port"],
                smtp_user=cfg["smtp_user"],
                smtp_pass=cfg["smtp_pass"],
                from_addr=from_sender,
                to_addr=clean_email,
                reply_to=f"NovusDigital <{admin_recipient}>",
                subject=customer_subject,
                text_body=customer_text_body,
                html_body=customer_html_body
            )
            if customer_sent:
                print(f"✅ [CUSTOMER EMAIL DELIVERED] Successfully delivered to {clean_email}")
            else:
                print(f"❌ [CUSTOMER EMAIL FAILED] {customer_error}")

            # Update status in leads.json
            lead_record["admin_email_sent"] = admin_sent
            lead_record["customer_email_sent"] = customer_sent
            lead_record["status"] = "SENT" if (admin_sent and customer_sent) else ("PARTIAL" if (admin_sent or customer_sent) else "FAILED_SMTP")
            with open(LEADS_FILE, "w", encoding="utf-8") as f:
                json.dump(leads_list, f, indent=2)
        else:
            print(f"ℹ️ [SMTP NOTICE] Live SMTP delivery is waiting for GMAIL_APP_PASSWORD in .env.")
            print(f"   Inquiry stored in {LEADS_FILE} and outbox logged in {OUTBOX_LOG}.")

        # 13. Send JSON Response
        response_message = f"Thank you, {clean_full_name}! Your project inquiry has been received. Our team will review your requirements and respond within 24 hours."

        self.send_json_response(
            True,
            response_message,
            200,
            extra={
                "ref_code": ref_code,
                "timestamp": timestamp,
                "client_name": clean_full_name,
                "recipient": admin_recipient,
                "admin_email_sent": admin_sent,
                "customer_email_sent": customer_sent,
                "admin_note": "Delivered to admin" if admin_sent else (admin_error or "Logged locally (SMTP app password pending in .env)"),
                "customer_note": "Delivered to client" if customer_sent else (customer_error or "Logged locally (SMTP app password pending in .env)")
            }
        )

    def send_json_response(self, success, message, status_code=200, extra=None):
        """Helper to write standard JSON response with proper headers."""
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

    cfg = get_config()
    with httpd:
        print(f"============================================================")
        print(f"🚀 NovusDigital Modern Server running at:")
        print(f"   Website:     http://localhost:{port}")
        print(f"   Quote API:   http://localhost:{port}/api/send-quote")
        print(f"   Admin Email: {cfg['admin_email']}")
        print(f"   Outbox Log:  {OUTBOX_LOG}")
        if cfg["smtp_pass"]:
            print(f"   SMTP Status: ✅ Live SMTP Delivery Active ({cfg['smtp_user']})")
        else:
            print(f"   SMTP Status: ℹ️ Ready (Set GMAIL_APP_PASSWORD in .env to send real emails)")
        print(f"============================================================")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server...")

if __name__ == "__main__":
    run()
