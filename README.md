<div align="center">
  <img src="guman_app_logo.png" alt="Gumaan Logo" width="140" />
  <h1>Gumaan (گمان)</h1>
  <p><strong>A REST API for distributing thousands of beautiful Urdu poetries</strong></p>
  <p>
    <a href="https://gumaan-allsabah.vercel.app/" target="_blank">Live API & Swagger Docs</a> •
    <a href="#features">Features</a> •
    <a href="#project-structure">Project Structure</a> •
    <a href="#getting-started">Getting Started</a>
  </p>
</div>

---

## Overview

**Gumaan** is a lightweight, fast RESTful API built in Python to serve curated Urdu poetry, poet profiles, and audio recitations [0.1.1]. Designed for developers building literary apps, bots, or daily poetry widgets, it organizes thousands of verses into structured, easy-to-consume JSON endpoints.

🌐 **Live Deployment:** [https://vercel.app]((https://gumaan-allsabah.vercel.app/)) [0.1.1]

---

## Features

* **Extensive Poetry Corpus:** Distributes thousands of curated Urdu verses alongside structured poet metadata (`poets.json`) [0.1.1].
* **Audio / Recitation Support:** Dedicated `listen` module for serving or streaming poetry recitations [0.1.1].
* **Custom Interactive Docs:** Built-in Swagger UI with custom styling (`swagger_ui_style.txt`) for effortless endpoint testing [0.1.1].
* **Automated Data Pipelines:** Includes dedicated scrapers (`Scrappers/`) and aggregation scripts to parse and bundle raw literary assets into clean JSON stores [0.1.1].
* **Serverless Deployment:** Configured for fast, zero-maintenance hosting on Vercel [0.1.1].

---

## Project Structure

```text
gumaan/
├── Scrappers/             # Data collection and parsing scripts
├── assets/                # Raw literary and media resources
├── clubbed_assets/        # Consolidated and merged poetry datasets
├── json_assets/           # Cleaned, structured JSON poetry files
├── listen/                # Audio recitation routes and handlers
├── routes/                # Modular REST API endpoint definitions
├── app.py                 # Main application entry point
├── guman_app_logo.png     # Project branding asset
├── poets.json             # Master metadata index of Urdu poets
├── requirements.txt       # Python dependencies
└── swagger_ui_style.txt   # Custom CSS/theming for Swagger UI
