import json
import os
import csv
from datetime import datetime, date, timedelta


class task:
    next_id = 1

    def __init__(self, title, due_date, description="", priority=2, category="учеба"):
        self.id = task.next_id
        task.next_id += 1

        self.title = title
        self.description = description
        self.due_date = due_date
        self.priority = priority
        self.category = category
        self.created_at = datetime.now()
        self.completed = False

    def days_left(self):
        return (self.due_date - date.today()).days

    def is_overdue(self):
        return self.due_date < date.today() and not self.completed

    def is_today(self):
        return self.due_date == date.today() and not self.completed

    def is_urgent(self):
        d = self.days_left()
        return 0 <= d <= 3 and not self.completed

    def status(self):
        if self.completed:
            return "выполнено"
        if self.is_overdue():
            return "просрочено"
        if self.is_today():
            return "сегодня"
        if self.is_urgent():
            return "срочно"
        return "активно"

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date.strftime("%Y-%m-%d"),
            "priority": self.priority,
            "category": self.category,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            "completed": self.completed
        }

    @classmethod
    def from_dict(cls, data):
        t = cls(
            data["title"],
            datetime.strptime(data["due_date"], "%Y-%m-%d").date(),
            data.get("description", ""),
            data.get("priority", 2),
            data.get("category", "учеба")
        )

        t.id = data["id"]
        t.created_at = datetime.strptime(data["created_at"], "%Y-%m-%d %H:%M:%S")
        t.completed = data.get("completed", False)

        if t.id >= cls.next_id:
            cls.next_id = t.id + 1

        return t


class tracker:
    def __init__(self, filename="tasks.json"):
        self.filename = filename
        self.tasks = []
        self.load()

    def add(self):
        title = input("название: ")
        description = input("описание: ")

        date_str = input("дата (дд.мм.гггг): ")
        due_date = datetime.strptime(date_str, "%d.%m.%Y").date()

        priority = int(input("приоритет (1-3): "))
        category = input("категория: ")

        t = task(title, due_date, description, priority, category)
        self.tasks.append(t)
        self.save()

    def show(self, tasks=None):
        if tasks is None:
            tasks = self.tasks

        if not tasks:
            print("нет задач")
            return

        for t in tasks:
            print("-" * 40)
            print("id:", t.id)
            print("название:", t.title)
            print("дата:", t.due_date.strftime("%d.%m.%Y"))
            print("категория:", t.category)
            print("статус:", t.status())
            print("осталось дней:", t.days_left())

    def today(self):
        self.show([t for t in self.tasks if t.is_today()])

    def overdue(self):
        self.show([t for t in self.tasks if t.is_overdue()])

    def urgent(self):
        self.show([t for t in self.tasks if t.is_urgent()])

    def complete(self):
        i = int(input("id задачи: "))
        for t in self.tasks:
            if t.id == i:
                t.completed = True
                self.save()
                return
        print("не найдено")

    def delete(self):
        i = int(input("id задачи: "))
        for t in self.tasks:
            if t.id == i:
                self.tasks.remove(t)
                self.save()
                return
        print("не найдено")

    def stats(self):
        total = len(self.tasks)
        done = len([t for t in self.tasks if t.completed])

        print("всего:", total)
        print("выполнено:", done)

    def export_csv(self):
        with open("tasks.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["id", "название", "дата", "статус"])

            for t in self.tasks:
                w.writerow([t.id, t.title, t.due_date, t.status()])

    def save(self):
        with open(self.filename, "w", encoding="utf-8") as f:
            json.dump([t.to_dict() for t in self.tasks], f, ensure_ascii=False)

    def load(self):
        if not os.path.exists(self.filename):
            return

        with open(self.filename, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.tasks = [task.from_dict(x) for x in data]


def menu():
    print("\n1 добавить")
    print("2 показать все")
    print("3 на сегодня")
    print("4 срочные")
    print("5 просроченные")
    print("6 выполнить")
    print("7 удалить")
    print("8 статистика")
    print("9 экспорт csv")
    print("0 выход")


def main():
    tr = tracker()

    while True:
        menu()
        c = input("выбор: ")

        if c == "1":
            tr.add()
        elif c == "2":
            tr.show()
        elif c == "3":
            tr.today()
        elif c == "4":
            tr.urgent()
        elif c == "5":
            tr.overdue()
        elif c == "6":
            tr.complete()
        elif c == "7":
            tr.delete()
        elif c == "8":
            tr.stats()
        elif c == "9":
            tr.export_csv()
        elif c == "0":
            tr.save()
            break
        else:
            print("ошибка")


main()