# Nama : Fadillah Akbar
# NPM : 25782039
# Kelas : TRI 2B


from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity)

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'rahasia-tri-polinela-2026'

db = SQLAlchemy(app)
jwt = JWTManager(app)

# ==========================================
# CHECKPOINT 1: MODEL DATABASE & RELASI ROLE
# ==========================================
# TODO: Inspeksi file database.db yang diberikan.
# Definisikan class model User, Poll, dan Vote di bawah ini.
# PERHATIAN: Perhatikan baik-baik tipe data dan nama,
# kolom untuk status polling,
# role pengguna, dan kolom platform di database bawaan!

# <TULIS MODEL DI SINI>


class User(db.Model):
    """
    Model data pengguna.
    """

    __tablename__ = "user"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role_type = db.Column(db.String(20), nullable=False)
    token = db.Column(db.String(255))

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "role_type": self.role_type,
            "token": self.token
        }


class Poll(db.Model):
    """
    Model untuk menyimpan data polling.
    """

    __tablename__ = "poll"

    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.String(255), nullable=False)
    option_a = db.Column(db.String(100), nullable=False)
    option_b = db.Column(db.String(100), nullable=False)
    status_polling = db.Column(db.String(20), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "question": self.question,
            "option_a": self.option_a,
            "option_b": self.option_b,
            "status_polling": self.status_polling
        }


class Vote(db.Model):
    """
    Model untuk menyimpan data voting pengguna.
    """

    __tablename__ = "vote"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    poll_id = db.Column(db.Integer, db.ForeignKey("poll.id"), nullable=False)
    choice = db.Column(db.String(1), nullable=False)
    client_platform = db.Column(db.String(50), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "poll_id": self.poll_id,
            "choice": self.choice,
            "client_platform": self.client_platform
        }


# ==========================================
# CHECKPOINT 2: AUTH & ENDPOINT KHUSUS ADMIN
# ==========================================


@app.route('/api/login', methods=['POST'])
def login():
    """
    Melakukan autentikasi pengguna dan menghasilkan JWT.
    """

    data = request.get_json()

    username = data.get("username")
    password = data.get("password")

    user = User.query.filter_by(username=username).first()

    if not user:
        return jsonify({"message": "Username tidak ditemukan"}), 401

    if not check_password_hash(user.password_hash, password):
        return jsonify({"message": "Password salah"}), 401

    access_token = create_access_token(identity=user.username)

    user.token = access_token
    db.session.commit()

    return jsonify({
        "message": "Login berhasil",
        "access_token": access_token,
        "role_type": user.role_type
    }), 200


@app.route('/api/polls', methods=['POST'])
@jwt_required()
def create_poll():
    """
    Membuat polling baru.
    Hanya ADMIN yang dapat membuat polling.
    """

    username = get_jwt_identity()

    user = User.query.filter_by(username=username).first()

    if user.role_type != "ADMIN":
        return jsonify({
            "message": "Forbidden. Hanya ADMIN yang dapat membuat polling."
        }), 403

    data = request.get_json()

    poll = Poll(
        question=data["question"],
        option_a=data["option_a"],
        option_b=data["option_b"],
        status_polling="OPEN"
    )

    db.session.add(poll)
    db.session.commit()

    return jsonify({
        "message": "Polling berhasil dibuat",
        "poll": poll.to_dict()
    }), 201


@app.route('/api/polls/<int:poll_id>/archive', methods=['PATCH'])
@jwt_required()
def archive_poll(poll_id):

    """
    Mengarsipkan polling.
    Hanya ADMIN yang dapat mengubah status polling menjadi ARCHIVED.
    """

    username = get_jwt_identity()

    user = User.query.filter_by(username=username).first()

    if user.role_type != "ADMIN":
        return jsonify({
            "message": "Forbidden."
            "Hanya ADMIN yang dapat mengarsipkan polling."
        }), 403

    poll = Poll.query.get(poll_id)

    if not poll:
        return jsonify({
            "message": "Polling tidak ditemukan"
        }), 404

    poll.status_polling = "ARCHIVED"

    db.session.commit()

    return jsonify({
        "message": "Polling berhasil diarsipkan",
        "poll": poll.to_dict()
    }), 200


# ==========================================
# CHECKPOINT 3: ENDPOINT VOTER & VALIDASI
# ==========================================


@app.route('/api/polls', methods=['GET'])
@jwt_required()
def get_polls():
    """
    Menampilkan seluruh polling yang masih berstatus OPEN.
    """

    polls = Poll.query.filter_by(status_polling="OPEN").all()

    return jsonify({
        "polls": [poll.to_dict() for poll in polls]
    }), 200


@app.route('/api/votes', methods=['POST'])
@jwt_required()
def vote():
    """
    Melakukan voting pada polling yang masih aktif.
    Setiap pengguna hanya boleh melakukan satu vote untuk setiap polling.
    """

    username = get_jwt_identity()

    user = User.query.filter_by(username=username).first()

    data = request.get_json()

    poll = Poll.query.get(data["poll_id"])

    if not poll:
        return jsonify({
            "message": "Polling tidak ditemukan."
        }), 404

    if poll.status_polling != "OPEN":
        return jsonify({
            "message": "Polling telah diarsipkan."
        }), 400

    cek_vote = Vote.query.filter_by(
        user_id=user.id,
        poll_id=data["poll_id"]
    ).first()

    if cek_vote:
        return jsonify({
            "message": "Anda sudah melakukan vote."
        }), 409

    vote = Vote(
        user_id=user.id,
        poll_id=data["poll_id"],
        choice=data["choice"],
        client_platform=data["client_platform"]
    )

    db.session.add(vote)
    db.session.commit()

    return jsonify({
        "message": "Vote berhasil."
    }), 201


if __name__ == '__main__':
    app.run(debug=True, port=5000)
