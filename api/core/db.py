from sqlite3 import Connection as SQLiteConnection

import aiosqlite
import sqlite_vec
from sqlalchemy import create_engine, event
from sqlalchemy.dialects.sqlite.aiosqlite import AsyncAdapt_aiosqlite_connection
from sqlalchemy.ext.asyncio.engine import create_async_engine
from sqlmodel import Session, text
from sqlmodel.ext.asyncio.session import AsyncSession

from api.core.env import Settings
from api.core.pydantic_type import json_serializer

# SQLite allows a single writer at a time. A busy timeout makes a connection wait for
# the lock instead of immediately raising "database is locked", which is what the
# scraper would otherwise hit while the API is reading.
_BUSY_TIMEOUT = 30  # seconds


def _use_wal(dbapi_connection: SQLiteConnection, _connection_record: object) -> None:
    """Put the database in WAL mode so readers no longer block on the scraper's writer."""
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")
    cursor.close()


def _load_sqlite_vec(
    dbapi_connection: SQLiteConnection, _connection_record: object
) -> None:
    dbapi_connection.enable_load_extension(True)
    sqlite_vec.load(dbapi_connection)
    dbapi_connection.enable_load_extension(False)


async def _aload_sqlite_vec_async(conn: aiosqlite.Connection) -> None:
    await conn.enable_load_extension(True)
    await conn.load_extension(sqlite_vec.loadable_path())
    await conn.enable_load_extension(False)


def _aload_sqlite_vec(
    dbapi_connection: AsyncAdapt_aiosqlite_connection, _connection_record: object
) -> None:
    dbapi_connection.run_async(_aload_sqlite_vec_async)


engine = create_engine(
    f"sqlite+pysqlite:///{Settings().db_path}",
    json_serializer=json_serializer,
    connect_args={"timeout": _BUSY_TIMEOUT},
)

aengine = create_async_engine(
    f"sqlite+aiosqlite:///{Settings().db_path}",
    json_serializer=json_serializer,
    pool_size=20,
    max_overflow=30,
    connect_args={"timeout": _BUSY_TIMEOUT},
)

meta_engine = create_engine(
    f"sqlite+pysqlite:///{Settings().meta_db_path}",
    json_serializer=json_serializer,
    connect_args={"timeout": _BUSY_TIMEOUT},
)

ameta_engine = create_async_engine(
    f"sqlite+aiosqlite:///{Settings().meta_db_path}",
    json_serializer=json_serializer,
    pool_size=20,
    max_overflow=30,
    connect_args={"timeout": _BUSY_TIMEOUT},
)

for _engine in (engine, aengine.sync_engine, meta_engine, ameta_engine.sync_engine):
    event.listen(_engine, "connect", _use_wal)

event.listen(engine, "connect", _load_sqlite_vec)
event.listen(aengine.sync_engine, "connect", _aload_sqlite_vec)


def get_session():
    with Session(engine) as session:
        session.execute(text("PRAGMA foreign_keys=ON"))
        yield session


async def aget_session():
    async with AsyncSession(aengine) as session:
        await session.execute(text("pragma mmap_size=30000000000"))
        await session.execute(text("PRAGMA foreign_keys=ON"))
        yield session


def get_meta_session():
    with Session(meta_engine) as session:
        session.execute(text("PRAGMA foreign_keys=ON"))
        yield session


async def aget_meta_session():
    async with AsyncSession(ameta_engine) as session:
        await session.execute(text("pragma mmap_size=30000000000"))
        await session.execute(text("PRAGMA foreign_keys=ON"))
        yield session
