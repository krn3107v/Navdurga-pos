import os
from dotenv import load_dotenv

# Load environment variables first
load_dotenv()

from app import create_app
from app.extensions import db


config_name = os.getenv('FLASK_CONFIG', 'development')
app = create_app(config_name)

if __name__ == '__main__':
    # Try to initialize tables automatically on start if database is available
    with app.app_context():
        try:
            db.create_all()
            print("Successfully checked/created tables in database.")
        except Exception as e:
            print(f"Warning: Could not connect to database or create tables automatically: {e}")
            print("Please ensure your MySQL server is running and the database is configured in config.py or .env")

    # Run the server
    host = os.getenv('FLASK_RUN_HOST', '127.0.0.1')
    port = int(os.getenv('FLASK_RUN_PORT', 5000))
    app.run(host=host, port=port, debug=app.config['DEBUG'])
