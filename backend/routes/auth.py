from .. import db
from ..models.user import User 
from flask_jwt_extended import jwt_required, get_jwt_identity, create_access_token

from flask import Blueprint, request, jsonify

auth = Blueprint('auth', __name__)

@auth.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    if User.query.filter_by(email=email).first():
        return jsonify({'msg':'Email already registered'}), 400
    
    user = User(email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    return jsonify({'msg':'User registered successfully'}), 201


@auth.route('/login',methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({"msg": "Invalid credentials"}), 401

    access_token = create_access_token(identity=str(user.id))
    return jsonify(access_token=access_token), 200


@auth.route('/protected', methods=['GET'])
@jwt_required()
def protected():
    user_id = int(get_jwt_identity())
    return jsonify({"msg": f"Hello, user {user_id}! This is a protected route."}), 200
