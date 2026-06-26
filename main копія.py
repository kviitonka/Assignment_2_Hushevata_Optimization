import uuid
import random

import psycopg2
from psycopg2.extras import execute_values
from faker import Faker

HOST = 'localhost'
USER = 'postgres'
PASSWORD = 'your_password'
DATABASE = 'social_analytics'
PORT = '5432'

CREATORS_COUNT = 50_000
POSTS_COUNT = 300_000
ENGAGEMENTS_COUNT = 1_000_000
CHUNK_SIZE = 10_000

fake = Faker()


def insert_creators(cursor):
    print("Inserting into creators table...")

    query = """
        INSERT INTO creators
            (id, username, email, niche, registration_date, status)
        VALUES %s
    """

    creator_ids = []
    niches = ['Fashion', 'Beauty', 'IT', 'Literature', 'Student Life']

    for start in range(0, CREATORS_COUNT, CHUNK_SIZE):
        current_chunk_size = min(CHUNK_SIZE, CREATORS_COUNT - start)

        data = []
        for _ in range(current_chunk_size):
            cid = str(uuid.uuid4())
            creator_ids.append(cid)

            data.append(
                (
                    cid,
                    fake.user_name(),
                    fake.email(),
                    random.choice(niches),
                    fake.date_between(start_date = '-3y', end_date='today'),
                    random.choices(["active", "inactive"], weights=[80,20], k=1)[0],
                )
            )

        execute_values(cursor, query, data)
        print(f"Inserted {start + current_chunk_size} rows into creators...")

    print("Inserted into creators.")
    return creator_ids


def insert_posts(cursor, creator_ids):
    print("Inserting into posts...")

    query = """
        INSERT INTO posts
            (creator_id, content_type, duration_seconds, publish_date)
        VALUES %s
    """

    content_types = ["Reel", "Carousel", "Post", "Story"]

    for start in range(0, POSTS_COUNT, CHUNK_SIZE):
        current_chunk_size = min(CHUNK_SIZE, POSTS_COUNT - start)
        data = []
        for _ in range(current_chunk_size):
            c_type = random.choice(content_types)
            duration = random.randint(15, 90) if c_type in ['Reel', 'Story'] else None
            data.append(
                (
                    random.choice(creator_ids),
                    c_type,
                    duration,
                    fake.date_time_between(start_date = '-1y', end_date='now'),                )
            )

        execute_values(cursor, query, data)
        print(f"Inserted {start + current_chunk_size} rows into posts...")
    print("Fetching generated post IDs")
    cursor.execute("SELECT post_id FROM posts;")
    post_ids = [row[0] for row in cursor.fetchall()]

    return post_ids


def insert_engagements(cursor, post_ids):
    print("Inserting into engagements...")

    query = """
        INSERT INTO engagements
            (post_id, reaction_type, engagement_date)
        VALUES %s
    """

    reactions = ['like', 'save', 'comment', 'share']
    weights = [70, 15, 10, 5]

    for start in range(0, ENGAGEMENTS_COUNT, CHUNK_SIZE):
        current_chunk_size = min(CHUNK_SIZE, ENGAGEMENTS_COUNT - start)

        data = [
            (
                random.choice(post_ids),
                random.choices(reactions, weights=weights, k=1)[0],
                fake.date_time_between(start_date='-1y', end_date='now')
            )
            for _ in range(current_chunk_size)
        ]

        execute_values(cursor, query, data)
        print(f"Inserted {start + current_chunk_size} rows into engagements...")


def main():
    connection = psycopg2.connect(
        host=HOST,
        user=USER,
        password=PASSWORD,
        dbname=DATABASE,
        port=PORT,
    )

    try:
        with connection:
            with connection.cursor() as cursor:
                creator_ids = insert_creators(cursor)
                post_ids = insert_posts(cursor, creator_ids)
                insert_engagements(cursor, post_ids)

    finally:
        connection.close()


if __name__ == "__main__":
    main()
