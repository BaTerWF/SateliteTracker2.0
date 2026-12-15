from src.models import Satellite, TLE_Data

def save_tle_to_db(session, parsed_data, satellite_name="UNKNOWN"):
    """Сохраняет распарсенные данные TLE в базу данных."""
    
    # 1. Проверяем наличие спутника в базе
    satellite = session.query(Satellite).filter_by(norad_id=parsed_data['norad_id']).first()
    
    if not satellite:
        # Добавили обязательное поле name, чтобы избежать ошибки базы данных
        satellite = Satellite(
            norad_id=parsed_data['norad_id'],
            name=satellite_name,
            intl_designator=parsed_data['intl_designator']
        )
        session.add(satellite)
        session.commit()
        print(f"Добавлен новый спутник: {satellite.norad_id} ({satellite.name})")

    # 2. Проверяем, нет ли уже точно такой же эпохи
    existing_tle = session.query(TLE_Data).filter_by(
        satellite_id=parsed_data['norad_id'], 
        epoch=parsed_data['epoch']
    ).first()

    if existing_tle:
        print(f"Данные TLE для спутника {parsed_data['norad_id']} на эпоху {parsed_data['epoch']} уже существуют.")
        return

    # 3. Создаем запись TLE
    new_tle = TLE_Data(
        satellite_id=parsed_data['norad_id'],
        epoch=parsed_data['epoch'],
        bstar=parsed_data['bstar'],
        inclination=parsed_data['inclination'],
        raan=parsed_data['raan'],
        eccentricity=parsed_data['eccentricity'],
        arg_perigee=parsed_data['arg_perigee'],
        mean_anomaly=parsed_data['mean_anomaly'],
        mean_motion=parsed_data['mean_motion'],
        rev_num_at_epoch=parsed_data['rev_num_at_epoch'],
        line1=parsed_data['line1'],
        line2=parsed_data['line2']
    )
    
    session.add(new_tle)
    session.commit()
    print(f"Новые элементы TLE успешно сохранены для спутника {satellite.norad_id}.")

class TLERepository:
    """Storage operations for TLE refreshes; caller manages the transaction."""

    def __init__(self, db):
        self.db = db

    def tracked_ids(self):
        from sqlalchemy import select
        return set(self.db.scalars(select(Satellite.norad_id)))

    def insert_missing(self, rows):
        dialect = self.db.get_bind().dialect.name
        if dialect == "sqlite":
            from sqlalchemy.dialects.sqlite import insert
        elif dialect == "postgresql":
            from sqlalchemy.dialects.postgresql import insert
        else:
            raise NotImplementedError(f"Unsupported TLE database dialect: {dialect}")
        statement = insert(TLE_Data.__table__).on_conflict_do_nothing(
            index_elements=["satellite_id", "epoch"]
        )
        return self.db.execute(statement, rows).rowcount
