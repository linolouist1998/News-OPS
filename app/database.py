import os
import psycopg
from app.config import required


def get_connection():
    return psycopg.connect(host=os.getenv('POSTGRES_HOST', '127.0.0.1'),
                           port=os.getenv('POSTGRES_PORT', '5432'),
                           dbname=required('POSTGRES_DB'), user=required('POSTGRES_USER'),
                           password=required('POSTGRES_PASSWORD'), connect_timeout=5,
                           options='-c statement_timeout=5000')


def add_subscriber(email, source):
    with get_connection() as connection, connection.cursor() as cursor:
        cursor.execute('''INSERT INTO subscribers (email, source, active)
                          VALUES (%s, %s, FALSE)
                          ON CONFLICT (email, source) DO NOTHING RETURNING id''', (email, source))
        return cursor.fetchone() is not None


def get_subscribers():
    with get_connection() as connection, connection.cursor() as cursor:
        cursor.execute('SELECT email, source FROM subscribers WHERE active = TRUE ORDER BY id')
        return cursor.fetchall()


def claim_delivery(email, source, delivery_date):
    with get_connection() as connection, connection.cursor() as cursor:
        cursor.execute('''INSERT INTO delivery_history (email, source, delivery_date, status)
                          VALUES (%s, %s, %s, 'sending')
                          ON CONFLICT (email, source, delivery_date) DO NOTHING RETURNING id''',
                       (email, source, delivery_date))
        if cursor.fetchone() is not None:
            return 'claimed'
        cursor.execute('''SELECT status FROM delivery_history
                          WHERE email = %s AND source = %s AND delivery_date = %s''',
                       (email, source, delivery_date))
        row = cursor.fetchone()
        return row[0] if row else 'needs_review'


def update_delivery_status(email, source, delivery_date, status):
    with get_connection() as connection, connection.cursor() as cursor:
        cursor.execute('''UPDATE delivery_history SET status = %s, updated_at = CURRENT_TIMESTAMP
                          WHERE email = %s AND source = %s AND delivery_date = %s
                          AND status = 'sending' ''', (status, email, source, delivery_date))
        if cursor.rowcount != 1:
            raise RuntimeError('Expected one delivery record to update')


def check_ready():
    with get_connection() as connection, connection.cursor() as cursor:
        cursor.execute('SELECT id, email, source, active FROM subscribers LIMIT 0')
        cursor.execute('SELECT email, source, delivery_date, status, updated_at FROM delivery_history LIMIT 0')


def test_connection():
    with get_connection() as connection, connection.cursor() as cursor:
        cursor.execute('SELECT current_database()')
        print('Database connection successful!')
        print('Connected database:', cursor.fetchone()[0])
        cursor.execute('SELECT COUNT(*) FROM subscribers')
        print('Total subscribers:', cursor.fetchone()[0])
        cursor.execute('SELECT COUNT(*) FROM subscribers WHERE active = TRUE')
        print('Active subscriptions:', cursor.fetchone()[0])
    check_ready()
    print('Required tables available!')


if __name__ == '__main__':
    test_connection()
