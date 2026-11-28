# Novus Digital Agency 🚀

[![Status](https://img.shields.io/badge/Status-Production%20Ready-emerald?style=for-the-badge)](https://github.com/audhesh123/novus-digital-agency)
[![HTML5](https://img.shields.io/badge/HTML5-Modern%20Semantic-E34F26?style=for-the-badge&logo=html5&logoColor=white)](https://developer.mozilla.org/en-US/docs/Web/HTML)
[![CSS3](https://img.shields.io/badge/CSS3-Design%20Tokens-1572B6?style=for-the-badge&logo=css3&logoColor=white)](https://developer.mozilla.org/en-US/docs/Web/CSS)
[![JavaScript](https://img.shields.io/badge/JavaScript-ES6%2B%20Vanilla-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)](https://developer.mozilla.org/en-US/docs/Web/JavaScript)
[![Python](https://img.shields.io/badge/Python-3.8%2B-3776ab?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=for-the-badge)](LICENSE)

> **Modern, affordable website and app development platform.** Designed for startups, entrepreneurs, and growing businesses seeking state-of-the-art digital experiences at accessible, flat-rate pricing.

---

## 🌟 Overview

**Novus Digital** is a lightweight, ultra-modern digital agency web platform engineered for high conversion rates, modern aesthetics, and seamless lead generation. It includes:

1. **Standalone Production Web Application**: Dependency-free static site powered by semantic HTML5, pure CSS3 design tokens, glassmorphism, and modular vanilla JavaScript.
2. **Instant Interactive Quote Modal & Engine**: Real-time project cost calculator and interactive quotation modal accessible across all pages with automated cloud dispatch and local JSON logging.
3. **Dual Form Routing**: Direct serverless cloud email relay via Formspree, plus optional zero-dependency Python backend with live Gmail SMTP dispatch.
4. **Production Server & Routing**: Modern Python server with dynamic `$PORT` detection, port collision retry, and clean extension-less URL routing (e.g., `/services` -> `services.html`).

---

## ✨ Key Features

- 🎨 **Futuristic Design System**: Deep slate dark mode, glowing accents, glassmorphic cards, custom scrollbar, and smooth micro-animations.
- 📱 **100% Responsive & Accessible**: Fluid typography, mobile navigation drawer, and WCAG AA contrast compliance.
- 💡 **Instant Quote Modal**: Interactive modal accessible across all pages without requiring page reloads.
- 📧 **Direct SMTP / Gmail Email Dispatch**: Instant lead routing to client inbox with structured HTML email templates.
- 📬 **Serverless Formspree Integration**: Contact & quote forms work out-of-the-box on static hosting (Hostinger, GitHub Pages, Netlify, Vercel) without needing a backend server.
- 📂 **Multi-Filter Portfolio & Products**: Dynamic filtering across SaaS, E-commerce, Healthcare, Corporate, and Mobile App showcases.
- ⚡ **Zero Framework Overhead**: Sub-second loading speeds without bulky CSS or JS frameworks.

---

## 📁 Repository Structure

```text
├── index.html                   # High-converting homepage
├── services.html                # Detailed services catalog (8 core disciplines)
├── products.html                # Digital tools & SaaS products catalog
├── portfolio.html               # Filterable client work & case studies
├── about.html                   # Mission, team, values, and company vision
├── contact.html                 # Dedicated project inquiry and proposal form
├── privacy-policy.html          # GDPR & transparent privacy documentation
├── 404.html                     # Custom 404 error page
├── server.py                    # Local Python server with clean routing & /api/send-quote
├── leads.json                   # Structured persistent lead database
├── .env.example                 # Environment configuration template
├── .htaccess                    # Hostinger / Apache / LiteSpeed routing & caching
├── hostinger-deploy.zip         # 1-click deployment archive for Hostinger / cPanel
│
└── assets/
    ├── css/
    │   └── main.css             # Unified modern CSS design system & tokens
    ├── js/
    │   └── main.js              # Interactive modal, calculators, filters & AJAX forms
    └── images/                  # High-resolution vector mockups & SVG assets
```

---

## 🚀 Quick Start (Run Locally)

You can run the full website and quotation API locally with **Python 3** (no external package dependencies required):

```bash
# Start the local development server
python3 server.py
```

Open your browser to:
- 🌐 **Website**: [http://localhost:8080](http://localhost:8080)
- 📬 **Quote API**: `http://localhost:8080/api/send-quote`

*Note: If port 8080 is already in use by another app, the server will automatically bind to the next available port (e.g. 8081).*

---

## 🌐 Production Hosting

### Method 1: Hostinger / cPanel (Easiest)
1. Log in to [Hostinger hPanel](https://hpanel.hostinger.com) &rarr; **File Manager** &rarr; open `public_html`.
2. Upload `hostinger-deploy.zip`.
3. Right-click and choose **Extract** directly into `public_html`.
4. Your website is live with HTTPS, clean URLs, and browser caching!

### Method 2: GitHub Pages (100% Free)
1. Go to your repository settings: [github.com/audhesh123/novus-digital-agency/settings/pages](https://github.com/audhesh123/novus-digital-agency/settings/pages)
2. Select branch `main` and folder `/ (root)`, then click **Save**.
3. Live in 60 seconds at `https://audhesh123.github.io/novus-digital-agency/`.

### Method 3: Vercel / Netlify
1. Connect your GitHub repository to Vercel or Netlify.
2. Deploy with zero configuration (Root: `./`).

---

## ⚙️ Email & SMTP Setup (Optional)

Form submissions automatically forward through Formspree cloud relay. To also enable **direct Gmail SMTP delivery** via `server.py`:

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Open `.env` and set your credentials:
   ```ini
   RECIPIENT_EMAIL=audhesh123@gmail.com
   GMAIL_USER=your-email@gmail.com
   GMAIL_APP_PASSWORD=your-16-character-google-app-password
   ```
3. Restart `server.py` — lead submissions will dispatch real-time HTML notifications directly to your inbox.

---

## 🛠️ Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Front-End** | Semantic HTML5, Vanilla CSS3 (Design Tokens & Grid/Flexbox), ES6+ JavaScript |
| **Icons & Media** | Handcrafted SVG Vectors & Lucide Icons |
| **Typography** | [Plus Jakarta Sans](https://fonts.google.com/specimen/Plus+Jakarta+Sans) & [Inter](https://fonts.google.com/specimen/Inter) |
| **Backend & API** | Python 3 (`http.server`, `socketserver`, `smtplib`) |
| **Cloud Form Relay** | Formspree Serverless API |
| **Web Server Config** | Apache / LiteSpeed (`.htaccess`) with Gzip & SSL rules |

---

## 👤 Author & Support

- **Author**: Vicky Dubey / Novus Digital Team
- **GitHub**: [@audhesh123](https://github.com/audhesh123)
- **Email**: [audhesh123@gmail.com](mailto:audhesh123@gmail.com)

---

## 📜 License

This project is licensed under the [MIT License](LICENSE) — feel free to customize and deploy for your own business or client projects.
