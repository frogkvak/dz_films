import json
import os
from datetime import datetime
from typing import Dict, List, Optional

class MovieDatabase:
    def __init__(self, filename: str = "movies.json"):
        self.filename = filename
        self.movies: List[Dict] = []
        self.next_id: int = 1
        self.load_from_file()

    def generate_id(self) -> int:

        current_id = self.next_id
        self.next_id += 1
        return current_id

    def validate_year(self, year: str) -> bool:

        try:
            year_int = int(year)
            return 1800 <= year_int <= 2026
        except ValueError:
            return False

    def validate_rating(self, rating: str) -> bool:

        try:
            rating_float = float(rating)
            return 0.0 <= rating_float <= 10.0
        except ValueError:
            return False

    def validate_title(self, title: str) -> bool:

        return bool(title.strip())

    def add_movie(self) -> None:

        print("\n=== ДОБАВЛЕНИЕ ФИЛЬМА ===")

        while True:
            title = input("Название фильма: ").strip()
            if self.validate_title(title):
                break
            print("❌ Ошибка: Название не может быть пустым!")

        while True:
            year = input("Год выпуска (1800-2026): ").strip()
            if self.validate_year(year):
                break
            print("❌ Ошибка: Введите корректный год (1800-2026)!")

        while True:
            genre = input("Жанр: ").strip()
            if self.validate_title(genre):
                break
            print("❌ Ошибка: Жанр не может быть пустым!")

        while True:
            print("Статус:")
            print("  1 - Смотрю")
            print("  2 - Посмотрел")
            status_choice = input("Выберите (1 или 2): ").strip()
            if status_choice == "1":
                status = "смотрю"
                break
            elif status_choice == "2":
                status = "посмотрел"
                break
            print("❌ Ошибка: Выберите 1 или 2!")

        while True:
            rating = input("Рейтинг (0.0-10.0): ").strip()
            if self.validate_rating(rating):
                break
            print("❌ Ошибка: Введите рейтинг от 0.0 до 10.0!")

        movie = {
            "id": self.generate_id(),
            "title": title,
            "year": int(year),
            "genre": genre.lower(),
            "status": status,
            "rating": float(rating),
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        self.movies.append(movie)
        self.save_to_file()
        print(f"\n✅ Фильм '{title}' успешно добавлен с ID: {movie['id']}")

    def show_all_movies(self) -> None:

        print("\n=== СПИСОК ВСЕХ ФИЛЬМОВ ===")

        if not self.movies:
            print("📭 База данных пуста!")
            return

        self._print_movies(self.movies)

    def _print_movies(self, movies: List[Dict]) -> None:

        print(f"\n{'ID':<4} {'Название':<35} {'Год':<6} {'Жанр':<15} {'Статус':<12} {'Рейтинг':<8}")
        print("-" * 90)

        for movie in movies:
            title = movie['title'][:33] + ".." if len(movie['title']) > 35 else movie['title']
            print(f"{movie['id']:<4} {title:<35} {movie['year']:<6} "
                  f"{movie['genre']:<15} {movie['status']:<12} {movie['rating']:<8.1f}")

        print(f"\nВсего фильмов: {len(movies)}")

    def edit_movie(self) -> None:

        print("\n=== РЕДАКТИРОВАНИЕ ФИЛЬМА ===")

        try:
            movie_id = int(input("Введите ID фильма для редактирования: ").strip())
        except ValueError:
            print("❌ Ошибка: ID должен быть числом!")
            return

        movie = self._find_movie_by_id(movie_id)

        if not movie:
            print(f"❌ Фильм с ID {movie_id} не найден!")
            return

        print(f"\nРедактирование: {movie['title']}")
        print("(оставьте поле пустым, чтобы не изменять)")

        new_title = input(f"Название [{movie['title']}]: ").strip()
        if new_title and self.validate_title(new_title):
            movie['title'] = new_title
        elif new_title:
            print("❌ Ошибка: Название не может быть пустым!")

        new_year = input(f"Год [{movie['year']}]: ").strip()
        if new_year:
            if self.validate_year(new_year):
                movie['year'] = int(new_year)
            else:
                print("❌ Ошибка: Некорректный год!")

        new_genre = input(f"Жанр [{movie['genre']}]: ").strip()
        if new_genre and self.validate_title(new_genre):
            movie['genre'] = new_genre.lower()
        elif new_genre:
            print("❌ Ошибка: Жанр не может быть пустым!")

        new_status = input(f"Статус [{movie['status']}] (1-смотрю, 2-посмотрел): ").strip()
        if new_status:
            if new_status == "1":
                movie['status'] = "смотрю"
            elif new_status == "2":
                movie['status'] = "посмотрел"
            else:
                print("❌ Ошибка: Выберите 1 или 2!")

        new_rating = input(f"Рейтинг [{movie['rating']}]: ").strip()
        if new_rating:
            if self.validate_rating(new_rating):
                movie['rating'] = float(new_rating)
            else:
                print("❌ Ошибка: Некорректный рейтинг!")

        self.save_to_file()
        print("\n✅ Фильм успешно обновлен!")

    def delete_movie(self) -> None:

        print("\n=== УДАЛЕНИЕ ФИЛЬМА ===")

        try:
            movie_id = int(input("Введите ID фильма для удаления: ").strip())
        except ValueError:
            print("❌ Ошибка: ID должен быть числом!")
            return

        movie = self._find_movie_by_id(movie_id)

        if not movie:
            print(f"❌ Фильм с ID {movie_id} не найден!")
            return

        confirm = input(f"Вы уверены, что хотите удалить '{movie['title']}'? (да/нет): ").strip().lower()

        if confirm in ["да", "d", "yes", "y"]:
            self.movies.remove(movie)
            self.save_to_file()
            print(f"✅ Фильм '{movie['title']}' успешно удален!")
        else:
            print("❌ Удаление отменено")

    def _find_movie_by_id(self, movie_id: int) -> Optional[Dict]:

        for movie in self.movies:
            if movie['id'] == movie_id:
                return movie
        return None

    def search_movies(self) -> None:

        print("\n=== ПОИСК ФИЛЬМОВ ===")
        print("1 - Поиск по названию")
        print("2 - Фильтр по жанру")
        print("3 - Фильтр по статусу")
        print("4 - Фильтр по году")
        print("5 - Фильтр по рейтингу")

        choice = input("\nВыберите тип поиска (1-5): ").strip()

        if choice == "1":
            self._search_by_title()
        elif choice == "2":
            self._filter_by_genre()
        elif choice == "3":
            self._filter_by_status()
        elif choice == "4":
            self._filter_by_year()
        elif choice == "5":
            self._filter_by_rating()
        else:
            print("❌ Ошибка: Неверный выбор!")

    def _search_by_title(self) -> None:

        search_term = input("\nВведите название для поиска: ").strip().lower()

        if not search_term:
            print("❌ Ошибка: Поисковой запрос не может быть пустым!")
            return

        results = [m for m in self.movies if search_term in m['title'].lower()]

        if results:
            print(f"\n✅ Найдено фильмов: {len(results)}")
            self._print_movies(results)
        else:
            print("\n📭 Фильмы не найдены!")

    def _filter_by_genre(self) -> None:

        genre = input("\nВведите жанр: ").strip().lower()

        if not genre:
            print("❌ Ошибка: Жанр не может быть пустым!")
            return

        results = [m for m in self.movies if genre in m['genre'].lower()]

        if results:
            print(f"\n✅ Найдено фильмов в жанре '{genre}': {len(results)}")
            self._print_movies(results)
        else:
            print(f"\n📭 Фильмы в жанре '{genre}' не найдены!")

    def _filter_by_status(self) -> None:

        print("\nСтатус:")
        print("  1 - Смотрю")
        print("  2 - Посмотрел")

        choice = input("Выберите (1 или 2): ").strip()

        if choice == "1":
            status = "смотрю"
        elif choice == "2":
            status = "посмотрел"
        else:
            print("❌ Ошибка: Выберите 1 или 2!")
            return

        results = [m for m in self.movies if m['status'] == status]

        if results:
            print(f"\n✅ Найдено фильмов со статусом '{status}': {len(results)}")
            self._print_movies(results)
        else:
            print(f"\n📭 Фильмы со статусом '{status}' не найдены!")

    def _filter_by_year(self) -> None:

        year_input = input("\nВведите год: ").strip()

        if not self.validate_year(year_input):
            print("❌ Ошибка: Некорректный год!")
            return

        year = int(year_input)
        results = [m for m in self.movies if m['year'] == year]

        if results:
            print(f"\n✅ Найдено фильмов за {year} год: {len(results)}")
            self._print_movies(results)
        else:
            print(f"\n📭 Фильмы за {year} год не найдены!")

    def _filter_by_rating(self) -> None:

        print("\n1 - Минимальный рейтинг (>=)")
        print("2 - Максимальный рейтинг (<=)")

        choice = input("Выберите (1 или 2): ").strip()

        rating_input = input("Введите значение рейтинга (0.0-10.0): ").strip()

        if not self.validate_rating(rating_input):
            print("❌ Ошибка: Некорректный рейтинг!")
            return

        rating = float(rating_input)

        if choice == "1":
            results = [m for m in self.movies if m['rating'] >= rating]
            print(f"\n✅ Найдено фильмов с рейтингом >= {rating}: {len(results)}")
        elif choice == "2":
            results = [m for m in self.movies if m['rating'] <= rating]
            print(f"\n✅ Найдено фильмов с рейтингом <= {rating}: {len(results)}")
        else:
            print("❌ Ошибка: Выберите 1 или 2!")
            return

        if results:
            self._print_movies(results)
        else:
            print("\n📭 Фильмы не найдены!")

    def save_to_file(self) -> None:

        try:
            data = {
                "next_id": self.next_id,
                "movies": self.movies
            }
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"❌ Ошибка сохранения: {e}")

    def load_from_file(self) -> None:

        if not os.path.exists(self.filename):
            print("📭 Файл базы данных не найден. Создана новая база.")
            return

        try:
            with open(self.filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.next_id = data.get("next_id", 1)
                self.movies = data.get("movies", [])
            print(f"✅ Загружено {len(self.movies)} фильмов из базы данных.")
        except json.JSONDecodeError:
            print("❌ Ошибка: Файл поврежден. Создана новая база.")
        except Exception as e:
            print(f"❌ Ошибка загрузки: {e}")

    def show_statistics(self) -> None:

        print("\n=== СТАТИСТИКА ===")

        if not self.movies:
            print("📭 База данных пуста!")
            return

        total = len(self.movies)
        watching = len([m for m in self.movies if m['status'] == 'смотрю'])
        watched = len([m for m in self.movies if m['status'] == 'посмотрела'])
        avg_rating = sum(m['rating'] for m in self.movies) / total

        best_movie = max(self.movies, key=lambda x: x['rating'])

        genres = {}
        for movie in self.movies:
            genre = movie['genre']
            genres[genre] = genres.get(genre, 0) + 1

        print(f"Всего фильмов: {total}")
        print(f"Смотрю: {watching}")
        print(f"Посмотрела: {watched}")
        print(f"Средний рейтинг: {avg_rating:.2f}")
        print(f"Лучший фильм: {best_movie['title']} ({best_movie['rating']})")
        print(f"\nЖанры:")
        for genre, count in sorted(genres.items(), key=lambda x: x[1], reverse=True):
            print(f"  {genre}: {count}")


def show_menu() -> None:

    print("\n" + "=" * 50)
    print("🎬 БАЗА ДАННЫХ ФИЛЬМОВ".center(50))
    print("=" * 50)
    print("1. ➕ Добавить фильм")
    print("2. 📋 Показать все фильмы")
    print("3. ✏️  Редактировать фильм")
    print("4. 🗑️  Удалить фильм")
    print("5. 🔍 Поиск/Фильтр фильмов")
    print("6. 📊 Статистика")
    print("0. 🚪 Выход")
    print("=" * 50)


def add_sample_data(db: MovieDatabase) -> None:

    sample_movies = [
        {"title": "Побег из Шоушенка", "year": 1994, "genre": "драма", "status": "посмотрел", "rating": 9.3},
        {"title": "Крёстный отец", "year": 1972, "genre": "драма", "status": "посмотрел", "rating": 9.2},
        {"title": "Тёмный рыцарь", "year": 2008, "genre": "боевик", "status": "посмотрел", "rating": 9.0},
        {"title": "12 разгневанных мужчин", "year": 1957, "genre": "драма", "status": "посмотрел", "rating": 9.0},
        {"title": "Список Шиндлера", "year": 1993, "genre": "драма", "status": "посмотрел", "rating": 8.9},
        {"title": "Властелин колец: Возвращение короля", "year": 2003, "genre": "фантастика", "status": "посмотрел", "rating": 8.9},
        {"title": "Криминальное чтиво", "year": 1994, "genre": "драма", "status": "посмотрел", "rating": 8.9},
        {"title": "Хороший, плохой, злой", "year": 1966, "genre": "вестерн", "status": "посмотрел", "rating": 8.8},
        {"title": "Бойцовский клуб", "year": 1999, "genre": "драма", "status": "посмотрел", "rating": 8.8},
        {"title": "Форрест Гамп", "year": 1994, "genre": "драма", "status": "посмотрел", "rating": 8.8},
        {"title": "Начало", "year": 2010, "genre": "фантастика", "status": "посмотрел", "rating": 8.8},
        {"title": "Матрица", "year": 1999, "genre": "фантастика", "status": "посмотрел", "rating": 8.7},
        {"title": "Интерстеллар", "year": 2014, "genre": "фантастика", "status": "смотрю", "rating": 8.6},
        {"title": "Паразиты", "year": 2019, "genre": "драма", "status": "посмотрел", "rating": 8.6},
        {"title": "Унесённые призраками", "year": 2001, "genre": "аниме", "status": "посмотрел", "rating": 8.6},
    ]

    for movie_data in sample_movies:
        movie = {
            "id": db.generate_id(),
            "title": movie_data["title"],
            "year": movie_data["year"],
            "genre": movie_data["genre"],
            "status": movie_data["status"],
            "rating": movie_data["rating"],
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        db.movies.append(movie)

    db.save_to_file()
    print(f"✅ Добавлено {len(sample_movies)} тестовых фильмов!")


def main():

    db = MovieDatabase()


    if len(db.movies) == 0:
        print("\n📭 База пуста. Добавляем тестовые данные...")
        add_sample_data(db)

    while True:
        show_menu()

        choice = input("\nВыберите действие (0-6): ").strip()

        if choice == "1":
            db.add_movie()
        elif choice == "2":
            db.show_all_movies()
        elif choice == "3":
            db.edit_movie()
        elif choice == "4":
            db.delete_movie()
        elif choice == "5":
            db.search_movies()
        elif choice == "6":
            db.show_statistics()
        elif choice == "0":
            print("\n👋 До свидания!")
            break
        else:
            print("\n❌ Ошибка: Неверная команда! Попробуйте снова.")


if __name__ == "__main__":
    main()