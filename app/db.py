"""SQLite ma'lumotlar bazasi bilan ishlash."""
from __future__ import annotations

import asyncio
from typing import Any, Iterable

import aiosqlite

from app.country import COUNTRY
from app.demo_menu import DEMO_MENUS

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id          INTEGER PRIMARY KEY,
    full_name   TEXT,
    username    TEXT,
    phone       TEXT,
    lang        TEXT,
    created_at  TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS categories (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    name      TEXT NOT NULL,
    position  INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS products (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id   INTEGER NOT NULL REFERENCES categories(id) ON DELETE CASCADE,
    name          TEXT NOT NULL,
    description   TEXT NOT NULL DEFAULT '',
    price         INTEGER NOT NULL,
    photo         TEXT,
    is_available  INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS cart (
    user_id     INTEGER NOT NULL,
    product_id  INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    quantity    INTEGER NOT NULL,
    PRIMARY KEY (user_id, product_id)
);

CREATE TABLE IF NOT EXISTS orders (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL,
    customer_name   TEXT NOT NULL,
    username        TEXT,
    delivery_type   TEXT NOT NULL,
    address         TEXT,
    latitude        REAL,
    longitude       REAL,
    phone           TEXT NOT NULL,
    payment         TEXT NOT NULL,
    comment         TEXT,
    items_total     INTEGER NOT NULL,
    delivery_price  INTEGER NOT NULL DEFAULT 0,
    status          TEXT NOT NULL DEFAULT 'new',
    created_at      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS order_items (
    order_id    INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_id  INTEGER,
    name        TEXT NOT NULL,
    price       INTEGER NOT NULL,
    quantity    INTEGER NOT NULL
);

-- Xodimlarga yuborilgan buyurtma xabarlari (holat o'zgarganda tahrirlash uchun)
CREATE TABLE IF NOT EXISTS order_messages (
    order_id    INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    chat_id     INTEGER NOT NULL,
    message_id  INTEGER NOT NULL,
    PRIMARY KEY (chat_id, message_id)
);

CREATE INDEX IF NOT EXISTS idx_orders_user ON orders(user_id);
CREATE INDEX IF NOT EXISTS idx_orders_created ON orders(created_at);
"""

MAX_QUANTITY = 99
FINISHED_STATUSES = ("done", "cancelled")


class Database:
    def __init__(self, path: str) -> None:
        self.path = path
        self._conn: aiosqlite.Connection | None = None
        # Bitta ulanishda tranzaksiyalar aralashib ketmasligi uchun
        self._lock = asyncio.Lock()

    # ---------- ulanish ----------

    async def connect(self) -> None:
        self._conn = await aiosqlite.connect(self.path)
        self._conn.row_factory = aiosqlite.Row
        await self._conn.execute("PRAGMA foreign_keys = ON")
        await self._conn.executescript(SCHEMA)
        await self._migrate()
        await self._conn.commit()

    async def _migrate(self) -> None:
        """Eski bazalarga yangi ustunlarni qo'shadi."""
        columns = {row["name"] for row in await self._fetchall("PRAGMA table_info(users)")}
        if "lang" not in columns:
            await self.conn.execute("ALTER TABLE users ADD COLUMN lang TEXT")

    async def close(self) -> None:
        if self._conn is not None:
            await self._conn.close()
            self._conn = None

    @property
    def conn(self) -> aiosqlite.Connection:
        if self._conn is None:
            raise RuntimeError("Database.connect() chaqirilmagan")
        return self._conn

    async def _fetchall(self, sql: str, params: Iterable[Any] = ()) -> list[dict[str, Any]]:
        async with self.conn.execute(sql, tuple(params)) as cursor:
            rows = await cursor.fetchall()
        return [dict(row) for row in rows]

    async def _fetchone(self, sql: str, params: Iterable[Any] = ()) -> dict[str, Any] | None:
        async with self.conn.execute(sql, tuple(params)) as cursor:
            row = await cursor.fetchone()
        return dict(row) if row else None

    async def _execute(self, sql: str, params: Iterable[Any] = ()) -> tuple[int, int | None]:
        """So'rovni bajaradi va (o'zgargan qatorlar soni, oxirgi id) qaytaradi."""
        async with self._lock:
            cursor = await self.conn.execute(sql, tuple(params))
            await self.conn.commit()
            return cursor.rowcount, cursor.lastrowid

    # ---------- namuna menyu ----------

    async def seed_demo_menu(self) -> bool:
        if await self._fetchone("SELECT 1 FROM categories LIMIT 1"):
            return False
        for category, products in DEMO_MENUS.get(COUNTRY.code, DEMO_MENUS["UZ"]).items():
            category_id = await self.add_category(category)
            for name, description, price in products:
                await self.add_product(category_id, name, description, price)
        return True

    # ---------- foydalanuvchilar ----------

    async def upsert_user(self, user_id: int, full_name: str, username: str | None) -> None:
        await self._execute(
            """
            INSERT INTO users (id, full_name, username) VALUES (?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET full_name = excluded.full_name, username = excluded.username
            """,
            (user_id, full_name, username),
        )

    async def get_user(self, user_id: int) -> dict[str, Any] | None:
        return await self._fetchone("SELECT * FROM users WHERE id = ?", (user_id,))

    async def set_user_phone(self, user_id: int, phone: str) -> None:
        await self._execute("UPDATE users SET phone = ? WHERE id = ?", (phone, user_id))

    async def get_user_lang(self, user_id: int) -> str | None:
        row = await self._fetchone("SELECT lang FROM users WHERE id = ?", (user_id,))
        return row["lang"] if row else None

    async def set_user_lang(self, user_id: int, lang: str) -> None:
        await self._execute("UPDATE users SET lang = ? WHERE id = ?", (lang, user_id))

    async def get_all_user_ids(self) -> list[int]:
        rows = await self._fetchall("SELECT id FROM users ORDER BY id")
        return [row["id"] for row in rows]

    async def count_users(self) -> int:
        row = await self._fetchone("SELECT COUNT(*) AS cnt FROM users")
        return row["cnt"] if row else 0

    # ---------- kategoriyalar ----------

    async def list_categories(self, only_with_products: bool = True) -> list[dict[str, Any]]:
        if only_with_products:
            return await self._fetchall(
                """
                SELECT c.* FROM categories c
                WHERE EXISTS (
                    SELECT 1 FROM products p WHERE p.category_id = c.id AND p.is_available = 1
                )
                ORDER BY c.position, c.id
                """
            )
        return await self._fetchall(
            """
            SELECT c.*, (SELECT COUNT(*) FROM products p WHERE p.category_id = c.id) AS products_count
            FROM categories c ORDER BY c.position, c.id
            """
        )

    async def get_category(self, category_id: int) -> dict[str, Any] | None:
        return await self._fetchone("SELECT * FROM categories WHERE id = ?", (category_id,))

    async def add_category(self, name: str) -> int:
        _, last_id = await self._execute(
            """
            INSERT INTO categories (name, position)
            VALUES (?, (SELECT COALESCE(MAX(position), 0) + 1 FROM categories))
            """,
            (name,),
        )
        return int(last_id or 0)

    async def rename_category(self, category_id: int, name: str) -> None:
        await self._execute("UPDATE categories SET name = ? WHERE id = ?", (name, category_id))

    async def delete_category(self, category_id: int) -> None:
        await self._execute("DELETE FROM categories WHERE id = ?", (category_id,))

    # ---------- taomlar ----------

    async def list_products(self, category_id: int, only_available: bool = True) -> list[dict[str, Any]]:
        sql = "SELECT * FROM products WHERE category_id = ?"
        if only_available:
            sql += " AND is_available = 1"
        return await self._fetchall(sql + " ORDER BY id", (category_id,))

    async def get_product(self, product_id: int) -> dict[str, Any] | None:
        return await self._fetchone("SELECT * FROM products WHERE id = ?", (product_id,))

    async def add_product(
        self,
        category_id: int,
        name: str,
        description: str,
        price: int,
        photo: str | None = None,
    ) -> int:
        _, last_id = await self._execute(
            "INSERT INTO products (category_id, name, description, price, photo) VALUES (?, ?, ?, ?, ?)",
            (category_id, name, description, price, photo),
        )
        return int(last_id or 0)

    async def update_product(self, product_id: int, field: str, value: object) -> None:
        if field not in {"name", "description", "price", "photo"}:
            raise ValueError(field)
        await self._execute(f"UPDATE products SET {field} = ? WHERE id = ?", (value, product_id))

    async def toggle_product(self, product_id: int) -> None:
        await self._execute(
            "UPDATE products SET is_available = 1 - is_available WHERE id = ?", (product_id,)
        )

    async def delete_product(self, product_id: int) -> None:
        await self._execute("DELETE FROM products WHERE id = ?", (product_id,))

    # ---------- savat ----------

    async def get_cart(self, user_id: int) -> list[dict[str, Any]]:
        return await self._fetchall(
            """
            SELECT p.id AS product_id, p.name, p.price, p.is_available, c.quantity
            FROM cart c JOIN products p ON p.id = c.product_id
            WHERE c.user_id = ?
            ORDER BY c.rowid
            """,
            (user_id,),
        )

    async def add_to_cart(self, user_id: int, product_id: int, quantity: int) -> None:
        await self._execute(
            """
            INSERT INTO cart (user_id, product_id, quantity) VALUES (?, ?, ?)
            ON CONFLICT(user_id, product_id)
            DO UPDATE SET quantity = MIN(quantity + excluded.quantity, ?)
            """,
            (user_id, product_id, quantity, MAX_QUANTITY),
        )

    async def change_cart_quantity(self, user_id: int, product_id: int, delta: int) -> None:
        async with self._lock:
            await self.conn.execute(
                "UPDATE cart SET quantity = MIN(quantity + ?, ?) WHERE user_id = ? AND product_id = ?",
                (delta, MAX_QUANTITY, user_id, product_id),
            )
            await self.conn.execute(
                "DELETE FROM cart WHERE user_id = ? AND quantity <= 0", (user_id,)
            )
            await self.conn.commit()

    async def clear_cart(self, user_id: int) -> None:
        await self._execute("DELETE FROM cart WHERE user_id = ?", (user_id,))

    # ---------- buyurtmalar ----------

    async def create_order(self, order: dict[str, Any], items: list[dict[str, Any]]) -> int:
        """Buyurtmani saqlaydi va foydalanuvchi savatini tozalaydi (bitta tranzaksiyada)."""
        async with self._lock:
            try:
                cursor = await self.conn.execute(
                    """
                    INSERT INTO orders (
                        user_id, customer_name, username, delivery_type, address, latitude,
                        longitude, phone, payment, comment, items_total, delivery_price, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        order["user_id"],
                        order["customer_name"],
                        order.get("username"),
                        order["delivery_type"],
                        order.get("address"),
                        order.get("latitude"),
                        order.get("longitude"),
                        order["phone"],
                        order["payment"],
                        order.get("comment"),
                        order["items_total"],
                        order["delivery_price"],
                        order["created_at"],
                    ),
                )
                order_id = int(cursor.lastrowid or 0)
                await self.conn.executemany(
                    "INSERT INTO order_items (order_id, product_id, name, price, quantity) VALUES (?, ?, ?, ?, ?)",
                    [
                        (order_id, item["product_id"], item["name"], item["price"], item["quantity"])
                        for item in items
                    ],
                )
                await self.conn.execute("DELETE FROM cart WHERE user_id = ?", (order["user_id"],))
                await self.conn.commit()
            except Exception:
                await self.conn.rollback()
                raise
        return order_id

    async def get_order(self, order_id: int) -> dict[str, Any] | None:
        return await self._fetchone("SELECT * FROM orders WHERE id = ?", (order_id,))

    async def get_order_items(self, order_id: int) -> list[dict[str, Any]]:
        return await self._fetchall(
            "SELECT * FROM order_items WHERE order_id = ? ORDER BY rowid", (order_id,)
        )

    async def update_order_status(self, order_id: int, new_status: str, expected_status: str) -> bool:
        """Holatni faqat u hali `expected_status` bo'lsa o'zgartiradi (ikki xodim bir vaqtda bossa ham)."""
        changed, _ = await self._execute(
            "UPDATE orders SET status = ? WHERE id = ? AND status = ?",
            (new_status, order_id, expected_status),
        )
        return changed > 0

    async def get_user_orders(self, user_id: int, limit: int = 5) -> list[dict[str, Any]]:
        return await self._fetchall(
            "SELECT * FROM orders WHERE user_id = ? ORDER BY id DESC LIMIT ?", (user_id, limit)
        )

    async def get_active_orders(self) -> list[dict[str, Any]]:
        return await self._fetchall(
            "SELECT * FROM orders WHERE status NOT IN (?, ?) ORDER BY id", FINISHED_STATUSES
        )

    async def add_order_message(self, order_id: int, chat_id: int, message_id: int) -> None:
        await self._execute(
            "INSERT OR IGNORE INTO order_messages (order_id, chat_id, message_id) VALUES (?, ?, ?)",
            (order_id, chat_id, message_id),
        )

    async def get_order_messages(self, order_id: int) -> list[dict[str, Any]]:
        return await self._fetchall(
            "SELECT chat_id, message_id FROM order_messages WHERE order_id = ?", (order_id,)
        )

    # ---------- statistika ----------

    async def order_stats(self, since: str) -> dict[str, int]:
        row = await self._fetchone(
            """
            SELECT COUNT(*) AS orders, COALESCE(SUM(items_total + delivery_price), 0) AS revenue
            FROM orders WHERE status != 'cancelled' AND created_at >= ?
            """,
            (since,),
        )
        return {"orders": row["orders"], "revenue": row["revenue"]} if row else {"orders": 0, "revenue": 0}

    async def top_products(self, since: str, limit: int = 5) -> list[dict[str, Any]]:
        return await self._fetchall(
            """
            SELECT oi.name, SUM(oi.quantity) AS quantity
            FROM order_items oi JOIN orders o ON o.id = oi.order_id
            WHERE o.status != 'cancelled' AND o.created_at >= ?
            GROUP BY oi.name ORDER BY quantity DESC LIMIT ?
            """,
            (since, limit),
        )
