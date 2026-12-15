"""Copy a stopped SQLite database into an empty, migrated PostgreSQL database."""
import argparse
from pathlib import Path
from sqlalchemy import create_engine, func, select, text
from src.database import Base
import src.models  # Register models.


def copy(sqlite_path, target_url, preserve_api_keys=False):
    path = Path(sqlite_path).resolve(strict=True)
    source = create_engine(f'sqlite:///file:{path}?mode=ro&uri=true')
    target = create_engine(target_url, hide_parameters=True)
    if target.dialect.name != 'postgresql':
        raise ValueError('Target must be PostgreSQL')
    try:
        with source.connect() as src, target.begin() as dst:
            tables = Base.metadata.sorted_tables
            for table in tables:
                if dst.execute(select(func.count()).select_from(table)).scalar_one():
                    if table.name == 'api_keys' and preserve_api_keys:
                        continue
                    raise ValueError(f'Target table {table.name} is not empty')
            for table in tables:
                rows = src.execute(select(table)).mappings()
                count = 0
                while chunk := rows.fetchmany(1000):
                    if table.name == 'api_keys' and preserve_api_keys:
                        from sqlalchemy.dialects.postgresql import insert
                        records = [{k: v for k, v in row.items() if k != 'id'} for row in chunk]
                        statement = insert(table).on_conflict_do_nothing(index_elements=['key'])
                        dst.execute(statement, records)
                    else:
                        dst.execute(table.insert(), [dict(row) for row in chunk])
                    count += len(chunk)
                print(f'{table.name}: {count}')
                if table.name in ('api_keys', 'observer_stations', 'tle_data'):
                    dst.execute(text("SELECT setval(pg_get_serial_sequence(:table_name, 'id'), COALESCE(MAX(id), 1), MAX(id) IS NOT NULL) FROM " + table.name), {'table_name': table.name})
    finally:
        source.dispose()
        target.dispose()


if __name__ == '__main__':
    import os
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sqlite_path')
    parser.add_argument('--preserve-api-keys', action='store_true', help='Keep existing destination keys and add missing source keys with new IDs')
    args = parser.parse_args()
    copy(args.sqlite_path, os.environ['DATABASE_URL'], preserve_api_keys=args.preserve_api_keys)
