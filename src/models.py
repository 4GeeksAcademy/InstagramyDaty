from datetime import datetime, timedelta
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, Table, UniqueConstraint
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()

post_hashtag = Table(
    "post_hashtag",
    Base.metadata,
    Column("post_id", ForeignKey("post.id"), primary_key=True),
    Column("hashtag_id", ForeignKey("hashtag.id"), primary_key=True),
    UniqueConstraint("post_id", "hashtag_id", name="uix_post_hashtag"),
)


class User(Base):
    __tablename__ = "user"
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(120), unique=True, nullable=False)
    full_name = Column(String(120))
    bio = Column(Text)
    website = Column(String(255))
    phone = Column(String(25))
    profile_image_url = Column(String(255))
    is_private = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    posts = relationship("Post", back_populates="author",
                         cascade="all, delete-orphan")
    comments = relationship(
        "Comment", back_populates="author", cascade="all, delete-orphan")
    likes = relationship("Like", back_populates="user",
                         cascade="all, delete-orphan")
    following = relationship("Follow", foreign_keys="Follow.follower_id",
                             back_populates="follower", cascade="all, delete-orphan")
    followers = relationship("Follow", foreign_keys="Follow.followed_id",
                             back_populates="followed", cascade="all, delete-orphan")
    stories = relationship("Story", back_populates="author",
                           cascade="all, delete-orphan")


class Post(Base):
    __tablename__ = "post"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("user.id"),
                     nullable=False, index=True)
    caption = Column(Text)
    location = Column(String(150))
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    author = relationship("User", back_populates="posts")
    media = relationship("Media", back_populates="post",
                         cascade="all, delete-orphan")
    comments = relationship(
        "Comment", back_populates="post", cascade="all, delete-orphan")
    likes = relationship("Like", back_populates="post",
                         cascade="all, delete-orphan")
    hashtags = relationship(
        "Hashtag", secondary=post_hashtag, back_populates="posts")


class Media(Base):
    __tablename__ = "media"
    id = Column(Integer, primary_key=True)
    post_id = Column(Integer, ForeignKey("post.id"), nullable=False)
    url = Column(String(255), nullable=False)
    media_type = Column(String(20), nullable=False)
    position = Column(Integer, default=0)
    post = relationship("Post", back_populates="media")


class Comment(Base):
    __tablename__ = "comment"
    id = Column(Integer, primary_key=True)
    post_id = Column(Integer, ForeignKey("post.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("user.id"), nullable=False)
    text = Column(Text, nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    post = relationship("Post", back_populates="comments")
    author = relationship("User", back_populates="comments")


class Like(Base):
    __tablename__ = "like"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("user.id"), nullable=False)
    post_id = Column(Integer, ForeignKey("post.id"), nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    __table_args__ = (
        UniqueConstraint("user_id", "post_id", name="uix_like_user_post"),
    )
    user = relationship("User", back_populates="likes")
    post = relationship("Post", back_populates="likes")


class Follow(Base):
    __tablename__ = "follow"
    id = Column(Integer, primary_key=True)
    follower_id = Column(Integer, ForeignKey("user.id"), nullable=False)
    followed_id = Column(Integer, ForeignKey("user.id"), nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    __table_args__ = (
        UniqueConstraint("follower_id", "followed_id", name="uix_follow_pair"),
    )
    follower = relationship("User", foreign_keys=[
                            follower_id], back_populates="following")
    followed = relationship("User", foreign_keys=[
                            followed_id], back_populates="followers")


class Hashtag(Base):
    __tablename__ = "hashtag"
    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    posts = relationship("Post", secondary=post_hashtag,
                         back_populates="hashtags")


class Story(Base):
    __tablename__ = "story"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("user.id"), nullable=False)
    url = Column(String(255), nullable=False)
    expires_at = Column(DateTime, nullable=False,
                        default=lambda: datetime.utcnow() + timedelta(hours=24))
    author = relationship("User", back_populates="stories")


try:
    from eralchemy2 import render_er
except Exception:
    render_er = None

if __name__ == "__main__":
    if render_er is None:
        print("Instala eralchemy2 para generar el diagrama")
    else:
        render_er(Base, "diagram.png")
        print("Diagrama generado")
