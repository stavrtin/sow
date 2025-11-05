import pandas as pd
from sqlalchemy import create_engine
import os
from sqlalchemy import text


def enter_data(df, engine, table_name):
    df.to_sql(
        table_name,
        engine,
        if_exists='append',
        index=False
    )
    print(f"Данные из файла перенесены в таблицу")

def add_date_reload(df):
    todays_date_str = pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')
    df['date_reload'] = todays_date_str
    return df

def add_filename(df, filename):
    df['filename'] = filename
    return df

def check_table(engine, table_name, schema='public'):
    try:
        # Пробуем прочитать таблицу
        df = pd.read_sql_table(table_name, engine, schema=schema)
        return True
    except ValueError as e:
        if "does not exist" in str(e):
            return False
        else:
            raise e
    except Exception as e:
        print(f"Произошла ошибка: {e}")
        return False

def clear_table(engine, table_name):
    with engine.connect() as conn:
        conn.execute(text(f"DELETE FROM {table_name}"))
        conn.commit()
    print(f"Таблица {table_name} очищена")


folder = '//hq.corp.mos.ru/EXT/DOOS/Отчетность Power BI/Источники данных/Служба одного окна'
table_name = 'sow'
db_connection_string = 'postgresql://postgres:psql907@10.3.214.139:5432/sow'
engine = create_engine(db_connection_string)

if check_table(engine, table_name, schema='public'):
    clear_table(engine, table_name)

    df_list = []  # Создаем пустой список для хранения датафреймов

    for filename in os.listdir(folder):
        if not filename.startswith('~$'):
            print(filename)
            file_path = os.path.join(folder, filename)
            df = pd.read_excel(file_path)
            df = add_filename(df, filename)
            df = add_date_reload(df)
            df_list.append(df)  # Добавляем каждый датафрейм в список

        # Объединяем все датафреймы в один
    final_df = pd.concat(df_list, ignore_index=True)
    final_df = final_df.drop_duplicates(subset=['Обращение'])
    enter_data(final_df, engine, table_name)