"""SQLAlchemy 2.0 models mirroring movie_booking_schema.sql.

The SQL script remains the source of truth. The signup trigger and Row Level
Security policies live only there, so don't use Base.metadata.create_all().
"""
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger, CheckConstraint, Column, DateTime, ForeignKey,
    ForeignKeyConstraint, Identity, Index, Integer, Numeric, Table, Text,
    UniqueConstraint, func, literal_column, text,
)
from sqlalchemy.dialects.postgresql import UUID, ExcludeConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    type_annotation_map = {
        str: Text,
        int: Integer,
        datetime: DateTime(timezone=True),
        Decimal: Numeric(8, 2),
        uuid.UUID: UUID(as_uuid=True),
    }


# Managed by Supabase Auth; declared only so the foreign key resolves
Table(
    "users", Base.metadata,
    Column("id", UUID(as_uuid=True), primary_key=True),
    schema="auth",
)


def pk() -> Mapped[int]: #return the primary key
    return mapped_column(BigInteger, Identity(always=True), primary_key=True)


def created() -> Mapped[datetime]: #return the time object was created
    return mapped_column(server_default=func.now())

########################## TABLES #############################
class Profile(Base):
    __tablename__ = "profiles"
    __table_args__ = (CheckConstraint("role in ('customer', 'admin')"),)

    id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("auth.users.id", ondelete="CASCADE"), primary_key=True)
    full_name: Mapped[str | None]
    role: Mapped[str] = mapped_column(server_default=text("'customer'"))
    created_at: Mapped[datetime] = created()

    bookings: Mapped[list["Booking"]] = relationship(back_populates="user")


class Movie(Base):
    __tablename__ = "movies"
    __table_args__ = (CheckConstraint("duration_minutes > 0"),)

    id: Mapped[int] = pk()
    title: Mapped[str]
    description: Mapped[str | None]
    duration_minutes: Mapped[int]
    rating: Mapped[str | None]
    poster_url: Mapped[str | None]
    created_at: Mapped[datetime] = created()

    showtimes: Mapped[list["Showtime"]] = relationship(back_populates="movie")


class Theater(Base):
    __tablename__ = "theaters"
    __table_args__ = (UniqueConstraint("name", "address"),)

    id: Mapped[int] = pk()
    name: Mapped[str]
    address: Mapped[str]

    screens: Mapped[list["Screen"]] = relationship(
        back_populates="theater", passive_deletes=True)


class Screen(Base):
    __tablename__ = "screens"
    __table_args__ = (UniqueConstraint("theater_id", "name"),)

    id: Mapped[int] = pk()
    theater_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("theaters.id", ondelete="CASCADE"))
    name: Mapped[str]

    theater: Mapped["Theater"] = relationship(back_populates="screens")
    seats: Mapped[list["Seat"]] = relationship(
        back_populates="screen", passive_deletes=True)
    showtimes: Mapped[list["Showtime"]] = relationship(back_populates="screen")


class Seat(Base):
    __tablename__ = "seats"
    __table_args__ = (
        CheckConstraint("seat_number > 0"),
        CheckConstraint("seat_type in ('standard', 'premium', 'accessible')"),
        UniqueConstraint("screen_id", "row_label", "seat_number"),
        UniqueConstraint("id", "screen_id"),
    )

    id: Mapped[int] = pk()
    screen_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("screens.id", ondelete="CASCADE"))
    row_label: Mapped[str]
    seat_number: Mapped[int]
    seat_type: Mapped[str] = mapped_column(server_default=text("'standard'"))

    screen: Mapped["Screen"] = relationship(back_populates="seats")


class Showtime(Base):
    __tablename__ = "showtimes"

    id: Mapped[int] = pk()
    movie_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("movies.id"))
    screen_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("screens.id"))
    starts_at: Mapped[datetime]
    ends_at: Mapped[datetime]
    base_price: Mapped[Decimal]

    __table_args__ = (
        CheckConstraint("base_price >= 0"),
        CheckConstraint("ends_at > starts_at"),
        UniqueConstraint("id", "screen_id"),
        ExcludeConstraint(
            ("screen_id", "="),
            (literal_column("tstzrange(starts_at, ends_at)"), "&&"),
            using="gist",
        ),
        Index(None, "movie_id", "starts_at"),
    )

    movie: Mapped["Movie"] = relationship(back_populates="showtimes")
    screen: Mapped["Screen"] = relationship(back_populates="showtimes")
    bookings: Mapped[list["Booking"]] = relationship(back_populates="showtime")


class Booking(Base):
    __tablename__ = "bookings"
    __table_args__ = (
        CheckConstraint(
            "status in ('pending', 'confirmed', 'cancelled', 'expired')"),
        CheckConstraint("total_price >= 0"),
        CheckConstraint("status <> 'pending' or expires_at is not null"),
        UniqueConstraint("id", "showtime_id"),
        Index(None, "user_id"),
        Index(None, "showtime_id"),
        Index(None, "expires_at", postgresql_where=text("status = 'pending'")),
    )

    id: Mapped[int] = pk()
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("profiles.id"))
    showtime_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("showtimes.id"))
    status: Mapped[str] = mapped_column(server_default=text("'pending'"))
    total_price: Mapped[Decimal]
    expires_at: Mapped[datetime | None] = mapped_column(
        server_default=text("now() + interval '5 minutes'"))
    created_at: Mapped[datetime] = created()

    user: Mapped["Profile"] = relationship(back_populates="bookings")
    showtime: Mapped["Showtime"] = relationship(back_populates="bookings")
    seats: Mapped[list["BookingSeat"]] = relationship(
        back_populates="booking",
        cascade="all, delete-orphan", passive_deletes=True)
    payments: Mapped[list["Payment"]] = relationship(back_populates="booking")


class BookingSeat(Base):
    __tablename__ = "booking_seats"
    __table_args__ = (
        UniqueConstraint("showtime_id", "seat_id"),
        CheckConstraint("price >= 0"),
        ForeignKeyConstraint(
            ["booking_id", "showtime_id"],
            ["bookings.id", "bookings.showtime_id"], ondelete="CASCADE"),
        ForeignKeyConstraint(
            ["showtime_id", "screen_id"],
            ["showtimes.id", "showtimes.screen_id"]),
        ForeignKeyConstraint(
            ["seat_id", "screen_id"], ["seats.id", "seats.screen_id"]),
        Index(None, "booking_id"),
    )

    id: Mapped[int] = pk()
    booking_id: Mapped[int] = mapped_column(BigInteger)
    showtime_id: Mapped[int] = mapped_column(BigInteger)
    screen_id: Mapped[int] = mapped_column(BigInteger)
    seat_id: Mapped[int] = mapped_column(BigInteger)
    price: Mapped[Decimal]

    booking: Mapped["Booking"] = relationship(back_populates="seats")
    seat: Mapped["Seat"] = relationship(viewonly=True)


class Payment(Base):
    __tablename__ = "payments"
    __table_args__ = (
        CheckConstraint("amount >= 0"),
        CheckConstraint(
            "status in ('pending', 'succeeded', 'failed', 'refunded')"),
        Index(None, "booking_id"),
        Index("one_successful_payment", "booking_id", unique=True, postgresql_where=text("status = 'succeeded'")),
    )

    id: Mapped[int] = pk()
    booking_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("bookings.id"))
    provider_payment_id: Mapped[str] = mapped_column(unique=True)
    amount: Mapped[Decimal]
    status: Mapped[str] = mapped_column(server_default=text("'pending'"))
    created_at: Mapped[datetime] = created()

    booking: Mapped["Booking"] = relationship(back_populates="payments")