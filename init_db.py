import psycopg2
from db_config import get_db_connection
import bcrypt

def init_database():
    """Initialize database tables and create default admin user"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute("DROP TABLE IF EXISTS address_to_groups CASCADE")
        cur.execute("DROP TABLE IF EXISTS addresses CASCADE")
        cur.execute("DROP TABLE IF EXISTS groups CASCADE")
        cur.execute("DROP TABLE IF EXISTS login CASCADE")
        
        cur.execute("""
            CREATE TABLE login (
                login_id SERIAL PRIMARY KEY,
                username VARCHAR(100) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                email VARCHAR(255) UNIQUE NOT NULL,
                role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'admin')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,
                status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'inactive'))
            )
        """)
        
        cur.execute("""
            CREATE TABLE addresses (
                address_id SERIAL PRIMARY KEY,
                user_id INTEGER REFERENCES login(login_id) ON DELETE CASCADE,
                full_name VARCHAR(255) NOT NULL,
                phone VARCHAR(50),
                email VARCHAR(255),
                company VARCHAR(255),
                department VARCHAR(255),
                job_title VARCHAR(255),
                street VARCHAR(255),
                city VARCHAR(100),
                state VARCHAR(100),
                zip VARCHAR(20),
                country VARCHAR(100),
                facebook_link VARCHAR(500),
                instagram_link VARCHAR(500),
                linkedin_link VARCHAR(500),
                nickname VARCHAR(100),
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cur.execute("""
            CREATE TABLE groups (
                group_id SERIAL PRIMARY KEY,
                group_name VARCHAR(255) UNIQUE NOT NULL,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cur.execute("""
            CREATE TABLE address_to_groups (
                id SERIAL PRIMARY KEY,
                address_id INTEGER REFERENCES addresses(address_id) ON DELETE CASCADE,
                group_id INTEGER REFERENCES groups(group_id) ON DELETE CASCADE,
                added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(address_id, group_id)
            )
        """)
        
        admin_password = bcrypt.hashpw('admin123'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        user_password = bcrypt.hashpw('user123'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        cur.execute("""
            INSERT INTO login (username, password, email, role, status)
            VALUES 
                ('admin', %s, 'admin@addressbook.com', 'admin', 'active'),
                ('john_doe', %s, 'john@example.com', 'user', 'active')
        """, (admin_password, user_password))
        
        cur.execute("""
            INSERT INTO groups (group_name, description)
            VALUES 
                ('Family', 'Family members and relatives'),
                ('Friends', 'Close friends and acquaintances'),
                ('Work', 'Work colleagues and professional contacts'),
                ('Business', 'Business partners and clients')
        """)
        
        cur.execute("SELECT login_id FROM login WHERE username = 'john_doe'")
        user_id = cur.fetchone()[0]
        
        cur.execute("""
            INSERT INTO addresses (user_id, full_name, phone, email, company, department, job_title, 
                                  street, city, state, zip, country, facebook_link, instagram_link, 
                                  linkedin_link, nickname, notes)
            VALUES 
                (%s, 'Jane Smith', '555-0101', 'jane.smith@example.com', 'Tech Corp', 'Engineering', 
                 'Senior Developer', '123 Main St', 'San Francisco', 'CA', '94102', 'USA',
                 'https://facebook.com/janesmith', 'https://instagram.com/janesmith', 
                 'https://linkedin.com/in/janesmith', 'Janey', 'Met at tech conference 2024'),
                (%s, 'Bob Johnson', '555-0102', 'bob.johnson@example.com', 'Design Studio', 'Creative', 
                 'Art Director', '456 Oak Ave', 'New York', 'NY', '10001', 'USA',
                 'https://facebook.com/bobjohnson', 'https://instagram.com/bobjohnson', 
                 'https://linkedin.com/in/bobjohnson', 'Bobby', 'College roommate, loves photography'),
                (%s, 'Alice Williams', '555-0103', 'alice.williams@example.com', 'Marketing Inc', 'Sales', 
                 'Sales Manager', '789 Pine Rd', 'Austin', 'TX', '78701', 'USA',
                 'https://facebook.com/alicewilliams', 'https://instagram.com/alicewilliams', 
                 'https://linkedin.com/in/alicewilliams', 'Ali', 'Business contact from Austin summit')
        """, (user_id, user_id, user_id))
        
        cur.execute("SELECT address_id FROM addresses LIMIT 3")
        address_ids = [row[0] for row in cur.fetchall()]
        
        if len(address_ids) >= 3:
            cur.execute("""
                INSERT INTO address_to_groups (address_id, group_id)
                VALUES 
                    (%s, 1),
                    (%s, 2),
                    (%s, 3),
                    (%s, 3)
            """, (address_ids[0], address_ids[1], address_ids[2], address_ids[0]))
        
        conn.commit()
        print("Database initialized successfully!")
        print("Default admin: username='admin', password='admin123'")
        print("Default user: username='john_doe', password='user123'")
        
    except Exception as e:
        conn.rollback()
        print(f"Error initializing database: {e}")
        raise
    finally:
        cur.close()
        conn.close()

if __name__ == '__main__':
    init_database()
