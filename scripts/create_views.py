from __future__ import annotations

from pathlib import Path

from sqlalchemy import text

from app.db.session import SessionLocal


def main() -> None:
    sql = Path("sql/views.sql").read_text(encoding="utf-8")
    session = SessionLocal()
    try:
        for statement in [s.strip() for s in sql.split(";\n") if s.strip()]:
            session.execute(text(statement))
        session.commit()
        print({"status": "views_created"})
    finally:
        session.close()


if __name__ == "__main__":
    main()