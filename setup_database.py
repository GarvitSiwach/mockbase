from sqlalchemy import create_engine, text


engine = create_engine("sqlite:///mockbase.db")


def create_database():
    with engine.begin() as connection:

        connection.execute(text("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                email VARCHAR(150) UNIQUE NOT NULL,
                phone VARCHAR(15),
                city VARCHAR(100)
            )
        """))

        connection.execute(text("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                price DECIMAL(10, 2) NOT NULL,
                stock INTEGER NOT NULL
            )
        """))

        connection.execute(text("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY,
                user_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                total_amount DECIMAL(10, 2),

                FOREIGN KEY (user_id)
                    REFERENCES users(id),

                FOREIGN KEY (product_id)
                    REFERENCES products(id)
            )
        """))

    print("Database created successfully.")


if __name__ == "__main__":
    create_database()