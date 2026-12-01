from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.schema import Column
from sqlalchemy.types import String
import os


db_name = os.getenv("FLOWERS_DB_NAME", "flowerdb")
db_url = 'mysql+pymysql://root@localhost:3306/' + db_name
engine = create_engine(db_url, echo=False)
Session = sessionmaker(bind=engine)
session = Session()
Base = declarative_base()


class Flower(Base):
    __tablename__ = 'flowers'
    name = Column(String, primary_key=True)
    flowering_months = Column(String)
    description = Column(String)

    @staticmethod
    def get(name):
        return session.get(Flower, name)
