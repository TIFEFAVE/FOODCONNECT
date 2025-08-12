from app import app, PORT
import os

if __name__ == '__main__':
    # Use debug mode only in development
    debug_mode = os.environ.get("FLASK_ENV") == "development"
    app.run(debug=debug_mode, host='0.0.0.0', port=PORT)
