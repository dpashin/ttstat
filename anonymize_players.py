import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from config import config

NAMES = [
    "Александров",
    "Борисов",
    "Васильев",
    "Григорьев",
    "Дмитриев",
    "Егоров",
    "Жуков",
    "Захаров",
    "Иванов",
    "Кузнецов",
    "Лебедев",
    "Макаров",
    "Николаев",
    "Орлов",
    "Петров",
    "Смирнов",
    "Титов",
    "Фёдоров",
    "Чернов",
    "Шевцов",
]
FIRST_NAMES = [
    "Александр",
    "Борис",
    "Василий",
    "Григорий",
    "Дмитрий",
    "Егор",
    "Ждан",
    "Захар",
    "Иван",
    "Константин",
    "Леонид",
    "Максим",
    "Никита",
    "Олег",
    "Павел",
    "Сергей",
    "Тимофей",
    "Фёдор",
    "Черныш",
    "Юрий",
]
PATRONYMICS = [
    "Александрович",
    "Борисович",
    "Васильевич",
    "Григорьевич",
    "Дмитриевич",
    "Егорович",
    "Жукович",
    "Захарович",
    "Иванович",
    "Кузьмич",
    "Леонидович",
    "Макарович",
    "Николаевич",
    "Олегович",
    "Петрович",
    "Смирнович",
    "Титыч",
    "Фёдорович",
    "Чернович",
    "Юрьевич",
]


def generate_fio(seed: int) -> str:
    random.seed(seed)
    name = random.choice(NAMES)
    first = random.choice(FIRST_NAMES)
    patronymic = random.choice(PATRONYMICS)
    return f"{name} {first} {patronymic}"


def main():
    config.validate()

    engine = create_engine(config.DATABASE_URL)
    session_factory = sessionmaker(bind=engine)
    session = session_factory()

    try:
        player_ids = set()
        result = session.execute(text("SELECT DISTINCT player1_id, player2_id FROM matches"))
        for row in result:
            player_ids.add(row[0])
            player_ids.add(row[1])

        player_names: dict[str, str] = {}
        for pid in player_ids:
            player_names[pid] = generate_fio(hash(pid))

        print(f"Found {len(player_ids)} unique players")

        updated = 0
        for pid, new_name in player_names.items():
            session.execute(
                text("""
                    UPDATE matches
                    SET player1_name = :name
                    WHERE player1_id = :player_id
                """),
                {"name": new_name, "player_id": pid},
            )
            session.execute(
                text("""
                    UPDATE matches
                    SET player2_name = :name
                    WHERE player2_id = :player_id
                """),
                {"name": new_name, "player_id": pid},
            )
            updated += 2

        session.commit()
        print(f"Updated {updated} player names")

    finally:
        session.close()


if __name__ == "__main__":
    main()
