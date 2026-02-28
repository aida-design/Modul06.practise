import threading
import time
import random
from abc import ABC, abstractmethod

# OBSERVER INTERFACES
class IObserver(ABC):
    @abstractmethod
    def update(self, stock_name, price):
        pass


class ISubject(ABC):
    @abstractmethod
    def attach(self, observer, stock_name):
        pass

    @abstractmethod
    def detach(self, observer, stock_name):
        pass

    @abstractmethod
    def notify(self, stock_name):
        pass

# STOCK EXCHANGE (SUBJECT)
class StockExchange(ISubject):
    def __init__(self):
        self._stocks = {}  # stock_name -> price
        self._observers = {}  # stock_name -> list of observers
        self._notification_stats = {}  # observer -> count

    def add_stock(self, stock_name, price):
        self._stocks[stock_name] = price
        self._observers[stock_name] = []
        print(f"[LOG] Акция {stock_name} добавлена по цене {price}")

    def attach(self, observer, stock_name):
        if stock_name in self._observers:
            self._observers[stock_name].append(observer)
            self._notification_stats.setdefault(observer, 0)
            print(f"[LOG] {observer.name} подписан на {stock_name}")

    def detach(self, observer, stock_name):
        if stock_name in self._observers and observer in self._observers[stock_name]:
            self._observers[stock_name].remove(observer)
            print(f"[LOG] {observer.name} отписан от {stock_name}")

    def set_price(self, stock_name, new_price):
        if stock_name not in self._stocks:
            print("[ERROR] Акция не найдена!")
            return

        print(f"\n[MARKET] Цена {stock_name} изменилась: {self._stocks[stock_name]} → {new_price}")
        self._stocks[stock_name] = new_price
        self.notify(stock_name)

    def notify(self, stock_name):
        for observer in self._observers.get(stock_name, []):
            threading.Thread(target=self._notify_async, args=(observer, stock_name)).start()

    def _notify_async(self, observer, stock_name):
        price = self._stocks[stock_name]
        observer.update(stock_name, price)
        self._notification_stats[observer] += 1

    def generate_report(self):
        print("\n===== ОТЧЕТ ПО ПОДПИСЧИКАМ =====")
        for observer, count in self._notification_stats.items():
            print(f"{observer.name} получил уведомлений: {count}")


# OBSERVERS
class Trader(IObserver):
    def __init__(self, name, min_price=None):
        self.name = name
        self.min_price = min_price

    def update(self, stock_name, price):
        if self.min_price and price < self.min_price:
            return
        print(f"[Trader {self.name}] {stock_name} новая цена: {price}")


class TradingBot(IObserver):
    def __init__(self, name, buy_below, sell_above):
        self.name = name
        self.buy_below = buy_below
        self.sell_above = sell_above

    def update(self, stock_name, price):
        if price < self.buy_below:
            print(f"[Bot {self.name}] Покупка {stock_name} по цене {price}")
        elif price > self.sell_above:
            print(f"[Bot {self.name}] Продажа {stock_name} по цене {price}")


class MobileApp(IObserver):
    def __init__(self, name):
        self.name = name

    def update(self, stock_name, price):
        print(f"[MobileApp {self.name}] Push: {stock_name} = {price}")


# CLIENT CODE (Simulation)
if __name__ == "__main__":

    exchange = StockExchange()

    # Добавляем акции
    exchange.add_stock("AAPL", 150)
    exchange.add_stock("TSLA", 250)
    exchange.add_stock("GOOG", 120)

    # Создаем наблюдателей
    trader1 = Trader("Alice", min_price=130)
    bot1 = TradingBot("AutoBot", buy_below=140, sell_above=260)
    mobile1 = MobileApp("UserApp")

    # Подписки
    exchange.attach(trader1, "AAPL")
    exchange.attach(bot1, "AAPL")
    exchange.attach(mobile1, "TSLA")
    exchange.attach(bot1, "TSLA")

    # Симуляция изменения цен
    for _ in range(5):
        stock = random.choice(["AAPL", "TSLA", "GOOG"])
        new_price = random.randint(100, 300)
        exchange.set_price(stock, new_price)
        time.sleep(1)

    # Удаляем подписчика
    exchange.detach(bot1, "TSLA")

    # Еще изменение цены
    exchange.set_price("TSLA", 280)

    # Генерация отчета
    time.sleep(2)
    exchange.generate_report()