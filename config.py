import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    DATABASE_URL = os.getenv("DATABASE_URL")
    USER_AGENT = os.getenv("USER_AGENT")
    REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT"))

    @classmethod
    def validate(cls):
        if not cls.DATABASE_URL:
            raise ValueError("DATABASE_URL not set in .env")
        if not cls.USER_AGENT:
            raise ValueError("USER_AGENT not set in .env")


config = Config()
