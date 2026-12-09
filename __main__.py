from bot import Bot
from config import Config

def main():
    Bot(Config('config.toml')).run_bot()

if __name__ == '__main__':
    main()
