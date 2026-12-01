from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.schema import Column
from sqlalchemy.types import String
import os

db_name = os.getenv("USERS_DB_NAME", "users")
db_url = 'mysql+pymysql://root@localhost:3306/' + db_name
engine = create_engine(db_url, echo=False)
Session = sessionmaker(bind=engine)
session = Session()
Base = declarative_base()


class Person(Base):
    __tablename__ = 'people'
    name = Column(String, primary_key=True)
    title = Column(String)
    description = Column(String)

    @staticmethod
    def get(name):
        return session.get(Person, name)
    
    def save(self):
        session.add(self)
        session.commit()
