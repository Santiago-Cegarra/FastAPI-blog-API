from contextlib import contextmanager
from typing import Optional
from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.db import SessionLocal
from data.users import USERS
from data.categories import CATEGORIES
from data.tags import TAGS
from app.models.category import CategoryORM
from app.models.tags import TagsORM
from app.models.users import User


def hash_password(plain: str) -> str:
    return PasswordHash.recommended().hash(plain)


@contextmanager
def atomic(db: Session):
    try:
        yield db.commit()
    except Exception:
        db.rollback()
        raise


def _user_by_email(db: Session, email: str) -> Optional[User]:
    return db.execute(
        select(User).where(
            User.email == email
        )
    ).scalars().first()


def _category_by_slug(db: Session, slug: str) -> Optional[CategoryORM]:
    return db.execute(
        select(CategoryORM).where(
            CategoryORM.slug == slug
        )
    ).scalars().first()


def _tag_by_name(db: Session, name: str) -> Optional[TagsORM]:
    return db.execute(
        select(TagsORM).where(
            TagsORM.tag_name == name
        )
    ).scalars().first()


def seed_users(db: Session) -> None:
    with atomic(db):
        for data in USERS:
            obj = _user_by_email(db, data["email"])
            if obj:
                changed = False
                if obj.full_name != data.get("full_name"):
                    obj.full_name = data.get("full-name")
                    changed = True
                if data.get("password"):
                    obj.hashed_password = hash_password(data["password"])
                    changed = True
                if data.get("role"):
                    obj.role = data.get("role")
                    changed = True
                if changed:
                    db.add()
            else:
                db.add(User(
                    email=data["email"],
                    full_name=data.get("full-name"),
                    role=data.get("role"),
                    hashed_password=hash_password(
                        data["password"]
                    )
                ))


def seed_categories(db: Session) -> None:
    with atomic(db):
        for data in CATEGORIES:
            obj = _category_by_slug(db, data["slug"])
            if obj:
                if obj.name != data["name"]:
                    obj.name = data["name"]
                    db.add()
            else:
                db.add(CategoryORM(
                    name=data["name"],
                    slug=data["slug"]
                ))


def seed_tags(db: Session) -> None:
    with atomic(db):
        for data in TAGS:
            obj = _tag_by_name(db, data["tag_name"])
            if obj:
                if obj.tag_name != data["tag_name"]:
                    obj.tag_name = data["tag_name"]
                    db.add()
            else:
                db.add(TagsORM(tag_name=data["tag_name"]))


def run_all() -> None:
    with SessionLocal() as db:
        seed_users(db)
        seed_categories(db)
        seed_tags(db)


def run_tags() -> None:
    with SessionLocal() as db:
        seed_tags(db)


def run_categories() -> None:
    with SessionLocal() as db:
        seed_categories(db)


def run_users() -> None:
    with SessionLocal() as db:
        seed_users(db)
