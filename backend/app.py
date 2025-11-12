from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
import os
import time

app = Flask(__name__)
CORS(app)  #  Enable CORS for all routes

# Function to connect to MySQL with retries (for container startup delays)
def get_db_connection():
    for _ in range(10):
        try:
            conn = mysql.connector.connect(
                host=os.environ.get('DB_HOST', 'db'),
                user=os.environ.get('DB_USER', 'root'),
                password=os.environ.get('DB_PASSWORD', 'root'),
                database=os.environ.get('DB_NAME', 'blog_db')
            )
            return conn
        except mysql.connector.Error:
            print("⏳ Waiting for MySQL to be ready...")
            time.sleep(3)
    raise Exception("❌ Could not connect to the MySQL database.")

#  Automatically create table if it doesn’t exist
def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS posts (
            id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(100),
            content TEXT
        )
    """)
    conn.commit()
    cursor.close()
    conn.close()
    print(" posts table is ready!")

@app.route('/')
def home():
    return jsonify({"message": "Welcome to Multi-Container Blog API!"})

#  Get all posts
@app.route('/posts', methods=['GET'])
def get_posts():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM posts")
    posts = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(posts)

#  Add new post
@app.route('/add', methods=['POST'])
def add_post():
    data = request.get_json()
    title = data.get('title')
    content = data.get('content')

    if not title or not content:
        return jsonify({"error": "Title and content are required"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO posts (title, content) VALUES (%s, %s)", (title, content))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": "Post added successfully!"})

#  Delete post
@app.route('/delete/<int:post_id>', methods=['DELETE'])
def delete_post(post_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM posts WHERE id = %s", (post_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": f"Post with ID {post_id} deleted successfully!"})

if __name__ == '__main__':
    print("🚀 Starting Flask App...")
    init_db()  #  Ensure table exists at startup
    app.run(host='0.0.0.0', port=5000)
