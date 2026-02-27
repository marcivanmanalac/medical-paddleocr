# Medical OCR Frontend

This directory contains the Vue 3 + Vite frontend for the Medical OCR application.

## Quick Start

Make sure you have installed the dependencies (`npm install`).

To run the development server and expose it to your local network:

```bash
npm run dev
```

The application will be accessible at `http://localhost:5173` and on your local IP address (e.g., `http://192.168.x.x:5173`) allowing you to test mobile camera capture!

> **Note:** For the full application to function, ensure the FastAPI backend is running simultaneously and MongoDB is started.

## Production Build

To build the static files for production (e.g. to serve with Nginx) without using Docker:

```bash
npm run build
```

This generates a `dist/` directory that can be served by any static file server.

For full architecture details, Docker instructions, and backend setup instructions, please see the **[Main Project README](../README.md)** located in the root directory.
