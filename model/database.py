import os
import psycopg
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Database:
    @classmethod
    def get_connection(cls):
        """
        Returns a new PostgreSQL connection based on the environmental configurations.
        """
        try:
            conn = psycopg.connect(
                host=os.getenv("DB_HOST", "localhost"),
                port=os.getenv("DB_PORT", "5432"),
                dbname=os.getenv("DB_NAME", "university_presence"),
                user=os.getenv("DB_USER", "presence_user"),
                password=os.getenv("DB_PASSWORD", "presence_password"),
                autocommit=False
            )
            return conn
        except Exception as e:
            print(f"Database connection error: {e}")
            raise e

    @classmethod
    def init_db(cls):
        """
        Executes the schema.sql file to set up all tables and initial seed data.
        """
        # Search for schema.sql in parent directory or current directory
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        schema_path = os.path.join(base_dir, "schema.sql")
        
        if not os.path.exists(schema_path):
            schema_path = "schema.sql"
            
        if not os.path.exists(schema_path):
            raise FileNotFoundError("schema.sql could not be found.")

        with open(schema_path, "r") as f:
            schema_sql = f.read()

        conn = cls.get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(schema_sql)
            conn.commit()
            print("Database initialized successfully.")
        except Exception as e:
            conn.rollback()
            print(f"Failed to initialize database: {e}")
            raise e
        finally:
            conn.close()
