#!/usr/bin/env python3
"""
Simple HTTP server to serve the frontend locally
"""

import http.server
import socketserver
import os
import webbrowser
import threading
import time

# Configuration
PORT = 8080
FRONTEND_DIR = '/Users/sauljts/Documents/projectos/RFP-RFI/frontend/build'

class CustomHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=FRONTEND_DIR, **kwargs)
    
    def end_headers(self):
        # Add CORS headers
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()

def start_server():
    """Start the HTTP server"""
    
    if not os.path.exists(FRONTEND_DIR):
        print(f"❌ Frontend build directory not found: {FRONTEND_DIR}")
        print("Please run 'npm run build' in the frontend directory first")
        return
    
    try:
        with socketserver.TCPServer(("", PORT), CustomHTTPRequestHandler) as httpd:
            print(f"🚀 Frontend server starting...")
            print(f"📁 Serving from: {FRONTEND_DIR}")
            print(f"🌐 URL: http://localhost:{PORT}")
            print(f"⚡ Features available:")
            print(f"   • Real Claude 3 Haiku AI responses")
            print(f"   • Download menu (JSON/PDF/Markdown)")
            print(f"   • AWS Solutions Architect perspective")
            print(f"   • Direct S3 upload and Lambda processing")
            print(f"\n🔄 Server running... Press Ctrl+C to stop")
            
            # Open browser after a short delay
            def open_browser():
                time.sleep(2)
                webbrowser.open(f'http://localhost:{PORT}')
            
            threading.Thread(target=open_browser, daemon=True).start()
            
            httpd.serve_forever()
            
    except KeyboardInterrupt:
        print(f"\n🛑 Server stopped")
    except Exception as e:
        print(f"❌ Error starting server: {e}")

def main():
    """Main function"""
    print("🖥️  Starting Local Frontend Server")
    print("=" * 35)
    
    start_server()

if __name__ == "__main__":
    main()
