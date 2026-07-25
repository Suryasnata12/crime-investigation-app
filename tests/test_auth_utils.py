import pytest
from datetime import datetime, timedelta
from src.backend.utils.auth import generate_refresh_token, validate_refresh_token, revoke_refresh_token, generate_token
from src.backend.models.user_model import User, Role
from src.database.db_init import db, init_db
import uuid
from flask import Flask


def setup_test_app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = 'test-secret-key'
    # Initialize DB without importing all app modules to avoid mapping conflicts
    from src.database.db_init import db
    db.init_app(app)
    with app.app_context():
        # Import all backend models to ensure SQLAlchemy mappers are registered
        from src.backend.models import user_model, case_model, evidence_model, suspect_model, analysis_model
        # Now create all tables
        db.create_all()
    return app


def test_refresh_token_lifecycle(monkeypatch):
    app = setup_test_app()
    with app.app_context():
        # Ensure viewer role exists
        viewer = Role.query.filter_by(name='Viewer').first()
        if not viewer:
            viewer = Role(name='Viewer', description='Viewer')
            db.session.add(viewer)
            db.session.commit()

        # Create a temporary user
        user = User(username=f'testuser_{uuid.uuid4().hex[:6]}', email='test@example.com', first_name='Test', last_name='User', role_id=viewer.id, is_active=True)
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()

        # Generate refresh token
        token = generate_refresh_token(user, days_valid=1)
        assert isinstance(token, str) and len(token) > 0

        # Validate token returns the user
        validated_user = validate_refresh_token(token)
        assert validated_user is not None
        assert validated_user.id == user.id

        # Revoke token
        revoked = revoke_refresh_token(token)
        assert revoked is True

        # Now validation should fail
        validated_user2 = validate_refresh_token(token)
        assert validated_user2 is None


def test_generate_token_payload():
    app = setup_test_app()
    with app.app_context():
        user = User.query.first()
        if not user:
            # create a basic user
            role = Role.query.filter_by(name='Viewer').first()
            if not role:
                role = Role(name='Viewer', description='Viewer')
                db.session.add(role)
                db.session.commit()
            user = User(username='sample_user', email='sample@example.com', first_name='Sample', last_name='User', role_id=role.id, is_active=True)
            user.set_password('pass123')
            db.session.add(user)
            db.session.commit()

        token = generate_token(user, expiration_minutes=1, fresh_login=True)
        assert isinstance(token, str)

