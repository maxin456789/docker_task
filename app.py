from flask import Flask, request, jsonify, render_template, url_for, redirect
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, declarative_base
import os


app = Flask(__name__)
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@db:5432/mydb")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Таблица
class Item(Base):
    __tablename__ = "items"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(String)

# Создание таблицы
Base.metadata.create_all(bind=engine)


#get запрос на полученные данных на html странице
@app.route("/")
def index():
    session = SessionLocal()
    try:
        items = session.query(Item).all()
        return render_template("index.html", items=items)
    finally:
        session.close()

@app.route('/post_data', methods=['POST'])
def my_form_post():
    description = request.form['input_description']
    name = request.form['input_name']
    input_data = {
        "name": name,
        "description": description
    }
    if not input_data or "name" not in input_data or name == '':
        return jsonify({"error": "name is required"}), 400

    session = SessionLocal()
    try:
        new_item = Item(name=input_data["name"], description=input_data.get("description"))
        session.add(new_item)
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
    return redirect(url_for('index'))


# Get запрос на получение всех записей
@app.route("/items", methods=["GET"])
def get_items():
    session = SessionLocal()
    try:
        # Делаем запрос к базе
        items = session.query(Item).all()
        # Превращаем в список словарей для JSON
        return jsonify([{"id": i.id, "name": i.name, "description": i.description} for i in items])
    finally:
        session.close()

# Post запрос на создание новой записи
@app.route("/items", methods=["POST"])
def create_item():
    data = request.get_json()
    if not data or "name" not in data:
        return jsonify({"error": "name is required"}), 400

    session = SessionLocal()
    try:
        new_item = Item(name=data["name"], description=data.get("description"))
        session.add(new_item)
        session.commit()
        return jsonify({"id": new_item.id}), 201
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
