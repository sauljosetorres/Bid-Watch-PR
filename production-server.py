#!/usr/bin/env python3
"""
Production-ready local server for RFP/RFI Platform
"""

import http.server
import socketserver
import os
import webbrowser
import threading
import time
import json

# Configuration
PORT = 3000
FRONTEND_DIR = '/Users/sauljts/Documents/projectos/RFP-RFI/frontend/build'

class ProductionHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=FRONTEND_DIR, **kwargs)
    
    def end_headers(self):
        # Add security headers
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('X-Frame-Options', 'DENY')
        self.send_header('X-XSS-Protection', '1; mode=block')
        self.send_header('Strict-Transport-Security', 'max-age=31536000; includeSubDomains')
        
        # Add CORS headers for API access
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        
        super().end_headers()
    
    def do_GET(self):
        # Handle SPA routing - serve index.html for non-file requests
        if not os.path.exists(os.path.join(FRONTEND_DIR, self.path.lstrip('/'))):
            if '.' not in self.path and self.path != '/':
                self.path = '/index.html'
        
        return super().do_GET()
    
    def log_message(self, format, *args):
        # Custom logging
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {format % args}")

def check_backend_health():
    """Check if backend services are healthy"""
    
    import boto3
    
    try:
        # Check Lambda functions
        lambda_client = boto3.client('lambda', region_name='us-east-1')
        
        functions = [
            'ProcessRFPDocument-prod',
            'GenerateResponse-prod'
        ]
        
        print("🔍 Backend Health Check:")
        all_healthy = True
        
        for function_name in functions:
            try:
                response = lambda_client.get_function(FunctionName=function_name)
                state = response['Configuration']['State']
                print(f"   ✅ {function_name}: {state}")
            except Exception as e:
                print(f"   ❌ {function_name}: Error - {e}")
                all_healthy = False
        
        return all_healthy
        
    except Exception as e:
        print(f"❌ Backend health check failed: {e}")
        return False

def start_production_server():
    """Start the production server"""
    
    if not os.path.exists(FRONTEND_DIR):
        print(f"❌ Frontend build directory not found: {FRONTEND_DIR}")
        print("Building frontend...")
        
        import subprocess
        try:
            result = subprocess.run(['npm', 'run', 'build'], 
                                  cwd='/Users/sauljts/Documents/projectos/RFP-RFI/frontend',
                                  capture_output=True, text=True)
            if result.returncode != 0:
                print(f"❌ Build failed: {result.stderr}")
                return
            print("✅ Frontend built successfully")
        except Exception as e:
            print(f"❌ Build error: {e}")
            return
    
    try:
        with socketserver.TCPServer(("", PORT), ProductionHTTPRequestHandler) as httpd:
            print(f"🚀 RFP/RFI Production Server Starting...")
            print(f"📁 Serving from: {FRONTEND_DIR}")
            print(f"🌐 Production URL: http://localhost:{PORT}")
            
            # Check backend health
            backend_healthy = check_backend_health()
            
            print(f"\\n🎯 Production Features:")
            print(f"   • Real Claude 3 Haiku AI responses")
            print(f"   • AWS Solutions Architect perspective")
            print(f"   • Download menu (JSON/PDF/Markdown)")
            print(f"   • Production backend: {'✅ Healthy' if backend_healthy else '⚠️  Issues'}")
            print(f"   • Security headers enabled")
            print(f"   • SPA routing support")
            
            print(f"\\n📊 Backend Resources:")
            print(f"   • ProcessRFPDocument-prod: Claude AI analysis")
            print(f"   • GenerateResponse-prod: AWS Solutions Architect responses")
            print(f"   • S3 Storage: rfp-rfi-documents-prod-530588481136")
            print(f"   • DynamoDB: RFP-Metadata-prod")
            
            print(f"\\n🔄 Server running... Press Ctrl+C to stop")
            print(f"\\n💡 Ready to use:")
            print(f"   1. Upload RFP/RFI documents")
            print(f"   2. Get real AI analysis from Claude")
            print(f"   3. Generate AWS Solutions Architect responses")
            print(f"   4. Download in JSON/PDF/Markdown formats")
            
            # Open browser after a short delay
            def open_browser():
                time.sleep(2)
                webbrowser.open(f'http://localhost:{PORT}')
            
            threading.Thread(target=open_browser, daemon=True).start()
            
            httpd.serve_forever()
            
    except KeyboardInterrupt:
        print(f"\\n🛑 Production server stopped")
    except Exception as e:
        print(f"❌ Server error: {e}")

def main():
    """Main function"""
    print("🏭 RFP/RFI Production Server")
    print("=" * 30)
    
    start_production_server()

if __name__ == "__main__":
    main()
