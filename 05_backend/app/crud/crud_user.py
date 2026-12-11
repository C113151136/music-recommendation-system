# app/crud/crud_user.py
from typing import List

from sqlmodel import Session, select

from app.model import UserSongPlay


def get_users(db: Session, skip: int = 0, limit: int = 100) -> List[str]:
    """Get all users with pagination"""
    statement = (
        select(UserSongPlay.user_id)
        .distinct()
        .order_by(UserSongPlay.user_id)  # 固定順序，分頁結果才穩定
        .offset(skip)
        .limit(limit)
    )
    users = db.exec(statement).all()
    return users


def get_user_history(db: Session, user_id: str) -> List[str]:
    """Get user listening history（播放次數多的排前面）"""
    statement = (
        select(UserSongPlay.song_id)
        .where(UserSongPlay.user_id == user_id)
        .order_by(UserSongPlay.play_count.desc())
    )
    songs = db.exec(statement).all()
    return songs
