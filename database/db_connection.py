
import pyodbc


def get_connection():

    try:
        connection_string = (
            "DRIVER={ODBC Driver 18 for SQL Server};"
            r"SERVER=PAVAN\SQLEXPRESS;"
            "DATABASE=ecommerce_analytics;"
            "Trusted_Connection=yes;"
            "Encrypt=yes;"
            "TrustServerCertificate=yes;"
        )

        connection = pyodbc.connect(
            connection_string,
            timeout=10
        )

        print("SQL Server connected successfully!")

        return connection

    except pyodbc.Error as error:

        print("Database connection failed!")
        print(error)

        return None


if __name__ == "__main__":

    connection = get_connection()

    if connection:

        cursor = connection.cursor()

        cursor.execute("SELECT DB_NAME()")

        print("Connected Database:", cursor.fetchone()[0])

        cursor.close()
        connection.close()

        print("Connection closed.")
