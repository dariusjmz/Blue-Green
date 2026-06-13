from sqlalchemy import create_engine, MetaData

engine = create_engine("mysql+pymysql://root:@host.docker.internal:3306/db")
metadata = MetaData()