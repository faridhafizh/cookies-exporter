# Cookie Exporter

<img src="https://img.shields.io/badge/Logo-Cookie%20Exporter-blue" />

**Cookie Exporter** is an interactive desktop application designed to extract and export all browser cookies from multiple browsers (Chrome, Firefox, Edge, Brave, Opera, etc.) in a user-friendly manner. The app allows users to select specific browsers, filter cookies by domain or name, and export the data in common formats (JSON, CSV, Netscape cookie file) for backup, migration, or development purposes.

## Features
- Provide a simple, interactive interface to export cookies.
- Support major browsers: Chrome, Firefox, Edge, Brave, Opera.
- Allow filtering by domain, cookie name.
- Export to multiple formats: JSON, CSV, and Netscape cookie format.
- Maintain user privacy by processing data locally without network transmission.

## Setup Instructions

### Prerequisites
- Node.js (v18+ recommended)
- Python (3.9+ recommended)

### Installation
1. Install Node.js dependencies:
   ```bash
   npm install
   ```

2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running the App
Start the app in development mode:
```bash
npm run dev
```

### Building the App
To build the app for production:
```bash
npm run build
```

## Tech Stack
- Electron
- React
- Vite
- Tailwind CSS
- Python
- SQLite