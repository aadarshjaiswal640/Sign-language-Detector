#!/usr/bin/env python
"""
Run script for the SignSpeak application.
This script provides a convenient way to run the application locally.
"""

import os
import argparse
from main import app

if __name__ == "__main__":
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Run the SignSpeak ASL Detection System')
    parser.add_argument('--host', default='0.0.0.0', help='Host to run the server on')
    parser.add_argument('--port', type=int, default=5000, help='Port to run the server on')
    parser.add_argument('--debug', action='store_true', help='Run in debug mode')
    args = parser.parse_args()

    # Print startup message
    print(f"Starting SignSpeak ASL Detection System...")
    print(f"Server running at http://{args.host}:{args.port}")
    print("Press Ctrl+C to stop the server")

    # Run the Flask application
    app.run(
        host=args.host,
        port=args.port,
        debug=args.debug
    )