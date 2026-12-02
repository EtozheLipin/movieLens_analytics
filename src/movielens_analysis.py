import json
from bs4 import BeautifulSoup
import os
import re
from collections import defaultdict
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import time
import pytest


class Links:
    """
    Analyzing data from links.csv
    """
    def __init__(self, path_to_the_file):
        """
        Put here any fields that you think you will need.
        """
        self.filepath = path_to_the_file
        self.config = self.read_file()
    
    def get_imdb(self, list_of_movies, list_of_fields):
        imdb_info = []
        files = os.listdir(self.config["data_directory"])
        for i in sorted(list_of_movies):
            if f'{i}.html' not in files:
                print("окак")
                input()
                self.get_html(i)
        for i in list_of_movies:
            movie = [i]
            soup = BeautifulSoup(self.read_file(file=f'{self.config["data_directory"]}{i}.html'), 'html.parser')
            for n in list_of_fields:
                movie.append(self.find_info(n, soup))
            imdb_info.append(movie)
        """
The method returns a list of lists [movieId, field1, field2, field3, ...] for the list of movies given as the argument (movieId).
        For example, [movieId, Director, Budget, Cumulative Worldwide Gross, Runtime].
        The values should be parsed from the IMDB webpages of the movies.
     Sort it by movieId descendingly.
        """
        return imdb_info
        
    def top_directors(self, n):
        """
        The method returns a dict with top-n directors where the keys are directors and 
        the values are numbers of movies created by them. Sort it by numbers descendingly.
        """
        try:
            directors_init = {}
            gen = self.read_csv()
            directors = {}
            for i in range(1000):
                try:
                    id = next(gen).split(',')[1]
                    data = self.get_imdb([id], ["Director"])[0][1]
                    for director in data:
                        directors_init[director] = directors_init[director] + 1 if director in directors_init else 1
                except (ValueError, TypeError):
                    continue
            directors = sorted(directors_init.items(), 
                                key=lambda x: x[1], 
                                reverse=True)
            directors = dict(directors[:n])
        except Exception as e:
            print(e)
            directors = {}
        return directors
        
    def most_expensive(self, n):
        """
        The method returns a dict with top-n movies where the keys are movie titles and
        the values are their budgets. Sort it by budgets descendingly.
        """
        try:
            movies = {}
            gen = self.read_csv()
            budgets = {}
            for i in range(1000):
                id = next(gen).split(',')[1]
                data = self.get_imdb([id], ["hero__primary-text", "budget"])[0]
                try:
                    budget = int(re.sub(r'[^\d,]', '', data[2][0]).replace(',', ''))
                    movies[data[1][0]] = budget
                except (ValueError, TypeError, IndexError):
                    continue
            budgets = sorted(movies.items(), 
                    key=lambda x: x[1], 
                    reverse=True)
            budgets = dict(budgets[:n])
        except Exception as e:
            print(e)
            budgets = {}
        return budgets
        
    def most_profitable(self, n):
        """
        The method returns a dict with top-n movies where the keys are movie titles and
        the values are the difference between cumulative worldwide gross and budget.
     Sort it by the difference descendingly.
        """
        try:
            movies = {}
            gen = self.read_csv()
            budgets = {}
            for i in range(1000):
                id = next(gen).split(',')[1]
                data = self.get_imdb([id], ["hero__primary-text", "budget", "Gross worldwide"])[0]
                try:
                    budget = int(re.sub(r'[^\d,]', '', data[3][0]).replace(',', '')) - int(re.sub(r'[^\d,]', '', data[2][0]).replace(',', ''))
                    movies[data[1][0]] = budget
                except (ValueError, TypeError, IndexError):
                    continue
            budgets = sorted(movies.items(), 
                    key=lambda x: x[1], 
                    reverse=True)
            budgets = dict(budgets[:n])
        except Exception as e:
            print(e)
            budgets = {}
        return budgets
        
    def longest(self, n):
        """
        The method returns a dict with top-n movies where the keys are movie titles and
        the values are their runtime. If there are more than one version – choose any.
     Sort it by runtime descendingly.
        """
        try:
            movies = {}
            gen = self.read_csv()
            runtimes = {}
            for i in range(1000):
                id = next(gen).split(',')[1]
                data = self.get_imdb([id], ["hero__primary-text", "runtime"])[0]
                try:
                    if data[2][1].endswith('min)'):
                        budget = int(re.sub(r'[^\d,]', '', data[2][1]).replace(',', ''))
                        movies[data[1][0]] = budget                  
                except (ValueError, TypeError, IndexError):
                    continue
            runtimes = sorted(movies.items(), 
                    key=lambda x: x[1], 
                    reverse=True)
            runtimes = dict(runtimes[:n])
        except Exception as e:
            print(e)
            runtimes = {}
        return runtimes       
        
    def top_cost_per_minute(self, n):
        """
        The method returns a dict with top-n movies where the keys are movie titles and
the values are the budgets divided by their runtime. The budgets can be in different currencies – do not pay attention to it. 
     The values should be rounded to 2 decimals. Sort it by the division descendingly.
        """
        try:
            movies = {}
            gen = self.read_csv()
            costs = {}
            for i in range(1000):
                id = next(gen).split(',')[1]
                data = self.get_imdb([id], ["hero__primary-text", "runtime", "budget"])[0]
                print(i)
                try:
                    if data[2][1].endswith('min)'):
                        budget = int(re.sub(r'[^\d,]', '', data[3][0]).replace(',', '')) / int(re.sub(r'[^\d,]', '', data[2][1]).replace(',', ''))
                        budget = round(budget, 2)
                        movies[data[1][0]] = budget
                except (ValueError, TypeError, IndexError):
                    continue
            costs = sorted(movies.items(), 
                    key=lambda x: x[1], 
                    reverse=True)
            costs = dict(costs[:n])
        except Exception as e:
            print(e)
            costs = {}
        return costs    
    
    def get_html(self, movieId):
        try:
            options = Options()
            options.binary_location = '/usr/bin/chromium-browser'
            
            # ОБЯЗАТЕЛЬНЫЕ аргументы
            options.add_argument('--headless')
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-gpu')
            options.add_argument('--window-size=1920,1080')
            
            # Маскируем под реальный браузер
            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option('useAutomationExtension', False)
            
            # User-Agent ОБЯЗАТЕЛЕН!
            options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
            
            # Создаем драйвер
            driver = webdriver.Chrome(options=options)
            
            # Выполняем JavaScript для маскировки
            driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            url = f"https://www.imdb.com/title/tt{movieId}/"
            print(f"Загружаем: {url}")
            
            # Загружаем страницу
            driver.get(url)
            
            # Ждем ДОЛЬШЕ - IMDB с защитой
            time.sleep(3)
            
            # Получаем HTML
            html = driver.page_source
            
            driver.quit()
            
            # Проверяем, не получили ли 403
            if "403 Forbidden" in html:
                return None
            
            self.read_file(file=f"{self.config['data_directory']}{movieId}.html", mode="w", data=html)
        except Exception as e:
            print(e)

    def read_file(self, file="../materials/config.json", mode="r", data=''):
        try:
            with open(file, mode, encoding="utf-8") as f:
                if file.endswith(".json"):
                    content = json.load(f)
                elif mode == "r":
                    content = f.read()
                else:
                    f.write(data)
                    content = ""
        except Exception as e:
            raise Exception(e)
        return content
    
    def read_csv(self):
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                while True:
                    line = f.readline()
                    if not line:  # Если строка пустая - конец файла
                        break
                    yield line
        except Exception as e:
            print(e)

            
    def find_info(self, info, soup):
        n = info.lower()
        data = soup.find(string=lambda text: n.lower() in text.lower() if text else False)
        try:
            data = json.loads(data.string)
            if n in data:
                try:
                    return [i["name"] for i in data[n]]
                except:
                    return data[n]["name"]
        except:
            try:
                data = data.parent
            except:
                try:
                    data = soup.select(f'[class*="{info}"]')[0]
                except:
                    return None
            texts = []
            while len(texts) < 1:
                data = data.parent                
                deep_elements = data.find_all(lambda tag: not tag.find_all())
                for elem in deep_elements:
                    text = elem.get_text(strip=True)
                    if text and len(text) < 100 and text.lower() != n:  # Фильтруем длинные тексты
                        texts.append(text)
            return texts


class Movies:
    """
    Analyzing data from movies.csv
    """
    def __init__(self, path_to_the_file):
        """
        Put here any fields that you think you will need.
        """    
        self.path_to_the_file = path_to_the_file
        self.data = []
        pattern = r'^(\d+),"(.+?)",(.+)$'
        with open (path_to_the_file, "r") as f:
            next(f)
            i = 0
            for line in f:
                if i >= 1000:
                    break    
                line = line.strip()
                match = re.match(pattern, line)
                if match:
                    movie_id = match.group(1)
                    title = match.group(2)
                    genres = match.group(3)
                    year = title[-5:-1]
                    self.data.append({
                        'movieId': movie_id,
                        'title': title,
                        'genres': genres,
                        'year': year
                    })
                i+=1

    def dist_by_release(self):
        """
        The method returns a dict or an OrderedDict where the keys are years and the values are counts. 
        You need to extract years from the titles. Sort it by counts descendingly.
        """
        release_years = {}
        for movie  in self.data:
            year = movie['year']
            if year in release_years:
                release_years[year] += 1
            else:
                release_years[year] = 1
        release_years = dict(
            sorted(release_years.items(), key=lambda item: item[1], reverse=True)
        )
            
        return release_years
    
    def dist_by_genres(self):
        """
        The method returns a dict where the keys are genres and the values are counts.
     Sort it by counts descendingly.
        """
        genres = {}
        for movie in self.data:
            genres_count = movie['genres'].split("|")
            for genre in genres_count:
                if genre in genres:
                    genres[genre] += 1
                else:
                    genres[genre] = 1
        genres = dict(
            sorted(genres.items(), key=lambda item: item[1], reverse=True)
        )
        return genres
        
    def most_genres(self, n):
        """
        The method returns a dict with top-n movies where the keys are movie titles and 
        the values are the number of genres of the movie. Sort it by numbers descendingly.
        """
        movies = {}
        for movie in self.data:
            movies[movie['title']] = len(movie['genres'].split('|'))
        movies = dict(
            sorted(movies.items(), key=lambda item: item[1], reverse=True)[:n]
        )
        return movies


class Ratings:
    def __init__(self, path_to_the_file):
        self.data = []

        movies_path = os.path.join(os.path.dirname(path_to_the_file), 'movies.csv')

        movies = {}
        with open(movies_path, encoding='utf-8') as f:
            next(f)
            for line in f:
                movie_id, title, *_ = line.strip().split(',')
                movies[int(movie_id)] = title

        with open(path_to_the_file, encoding='utf-8') as f:
            next(f)
            for line in f:
                user_id, movie_id, rating, timestamp = line.strip().split(',')
                timestamp = int(timestamp)

                self.data.append({
                    'user_id': int(user_id),
                    'movie_id': int(movie_id),
                    'title': movies.get(int(movie_id)),
                    'rating': float(rating),
                    'timestamp': timestamp,
                    'year': datetime.fromtimestamp(timestamp).year
                })

        self.data = self.data[:1000]        
        self.movies = self.Movies(self.data)
        self.users = self.Users(self.data)

    class Movies:
        def __init__(self, data):
            self.data = data

        def dist_by_year(self):
            result = defaultdict(int)
            for row in self.data:
                result[row['year']] += 1
            return dict(sorted(result.items()))

        def dist_by_rating(self):
            result = defaultdict(int)
            for row in self.data:
                result[row['rating']] += 1
            return dict(sorted(result.items()))

        def top_by_num_of_ratings(self, n):
            counter = defaultdict(int)
            for row in self.data:
                counter[row['title']] += 1
            return dict(sorted(counter.items(), key=lambda x: x[1], reverse=True)[:n])

        def top_by_ratings(self, n, metric='average'):
            ratings = defaultdict(list)
            for row in self.data:
                ratings[row['title']].append(row['rating'])

            def average(values):
                return sum(values) / len(values)

            def median(values):
                values = sorted(values)
                mid = len(values) // 2
                if len(values) % 2 == 0:
                    return (values[mid - 1] + values[mid]) / 2
                return values[mid]

            if metric == 'average':
                func = average
            elif metric == 'median':
                func = median
            else:
                raise ValueError("metric must be 'average' or 'median'")

            result = {
                title: round(func(vals), 2)
                for title, vals in ratings.items()
            }

            return dict(sorted(result.items(), key=lambda x: x[1], reverse=True)[:n])

        def top_controversial(self, n):
            ratings = defaultdict(list)
            for row in self.data:
                ratings[row['title']].append(row['rating'])

            def variance(values):
                avg = sum(values) / len(values)
                return sum((x - avg) ** 2 for x in values) / len(values)

            result = {
                title: round(variance(vals), 2)
                for title, vals in ratings.items()
            }

            return dict(sorted(result.items(), key=lambda x: x[1], reverse=True)[:n])

    class Users(Movies):
        def dist_by_num_of_ratings(self):
            counter = defaultdict(int)
            for row in self.data:
                counter[row['user_id']] += 1
            return dict(sorted(counter.items(), key=lambda x: x[1]))

        def dist_by_ratings(self, metric='average'):
            ratings = defaultdict(list)
            for row in self.data:
                ratings[row['user_id']].append(row['rating'])

            def average(values):
                return sum(values) / len(values)

            def median(values):
                values = sorted(values)
                mid = len(values) // 2
                if len(values) % 2 == 0:
                    return (values[mid - 1] + values[mid]) / 2
                return values[mid]

            if metric == 'average':
                func = average
            elif metric == 'median':
                func = median
            else:
                raise ValueError("metric must be 'average' or 'median'")

            result = {
                user: round(func(vals), 2)
                for user, vals in ratings.items()
            }

            return dict(sorted(result.items(), key=lambda x: x[1]))

        def top_controversial(self, n):
            ratings = defaultdict(list)
            for row in self.data:
                ratings[row['user_id']].append(row['rating'])
            def variance(values):
                avg = sum(values) / len(values)
                return sum((x - avg) ** 2 for x in values) / len(values)

            result = {
                user: round(variance(vals), 2)
                for user, vals in ratings.items()
            }

            return dict(sorted(result.items(), key=lambda x: x[1], reverse=True)[:n])
            
class Tags:
    """
    Analyzing data from tags.csv
    """
    def __init__(self, path_to_the_file):
        """
        Put here any fields that you think you will need.
        """
        self.path_to_the_file = path_to_the_file

    def create_list(self):
        tags_list = []
        with open(self.path_to_the_file, "r") as f:
            j = 0
            for i, line in enumerate(f):
                if i == 0 or i == 1:
                    continue
                if j >= 1000:
                    break        
                parts = line.strip().split(",")
                tags_list.append(parts[2])
                j+=1
        return tags_list 

    def create_set(self):
        tags_set = set()
        with open(self.path_to_the_file, "r") as f:
            j = 0
            for i, line in enumerate(f):
                if i == 0 or i == 1:
                    continue
                if j >= 1000:
                    break         
                parts = line.strip().split(",")
                tags_set.add(parts[2])
                j+=1 
        return tags_set

    def most_words(self, n):
        """
        The method returns top-n tags with most words inside. It is a dict 
 where the keys are tags and the values are the number of words inside the tag.
 Drop the duplicates. Sort it by numbers descendingly.
        """
        big_tags = {}
        tags = {}

        tags_set = self.create_set()

        for tag in tags_set:
            tags[tag] = 1 + tag.count(" ")

        sorted_tags = sorted(tags.items(), key=lambda item: item[1], reverse = True)

        for tag, value in sorted_tags[:n]:
            big_tags[tag] = value

        return big_tags

    def longest(self, n):
        """
        The method returns top-n longest tags in terms of the number of characters.
        It is a list of the tags. Drop the duplicates. Sort it by numbers descendingly.
        """
        big_tags = []
        tags = {}

        tags_set = self.create_set()

        for tag in tags_set:
            tags[tag] = len(tag)

        sorted_tags = [k for k, v in sorted(tags.items(), key=lambda item: item[1], reverse=True)]

        for tag in sorted_tags[:n]:
            big_tags.append(tag)

        big_tags.sort(key=str.lower)

        return big_tags


    def most_words_and_longest(self, n):
        """
        The method returns the intersection between top-n tags with most words inside and 
        top-n longest tags in terms of the number of characters.
        Drop the duplicates. It is a list of the tags.
        """
        longest_tags = set(self.longest(n))
        most_words_tags = set(self.most_words(n).keys())
        big_tags = list(longest_tags & most_words_tags)
        return big_tags
        
    def most_popular(self, n):
        """
        The method returns the most popular tags. 
        It is a dict where the keys are tags and the values are the counts.
        Drop the duplicates. Sort it by counts descendingly.
        """
        popular_tags = {}
        tags_list = self.create_list()

        for tag in tags_list:
            if tag in popular_tags:
                popular_tags[tag] += 1
            else:
                popular_tags[tag] = 1
        popular_tags = dict(
            sorted(popular_tags.items(), key=lambda item: item[1], reverse=True)[:n]
        )
        

        return popular_tags
        
    def tags_with(self, word):
        """
        The method returns all unique tags that include the word given as the argument.
        Drop the duplicates. It is a list of the tags. Sort it by tag names alphabetically.
        """
        tags_with_word = []

        tags_set = self.create_set()

        for tag in tags_set:
            if word in tag:
                tags_with_word.append(tag)

        tags_with_word.sort(key=str.lower)

        return tags_with_word

class TestMovieLens:
    @pytest.fixture
    def links(self, tmp_path):
        # Создаем фиктивный config.json
        config_file = tmp_path / "config.json"
        config_file.write_text('{"data_directory": "' + str(tmp_path) + '/"}')

        # Создаем фиктивный CSV
        csv_file = tmp_path / "links.csv"
        csv_file.write_text("index,movieId\n0,100\n1,101\n2,102\n")

        return Links(path_to_the_file=str(csv_file))

    # ------------------ top_directors ------------------
    def test_top_directors(self, links, monkeypatch):
        # Мокаем get_imdb
        def mock_get_imdb(ids, fields):
            return [[id_, ["Director1"]] for id_ in ids]
        monkeypatch.setattr(links, "get_imdb", mock_get_imdb)

        result = links.top_directors(2)
        assert isinstance(result, dict)
        for k, v in result.items():
            assert isinstance(k, str)
            assert isinstance(v, int)
        # Проверка сортировки по убыванию
        values = list(result.values())
        assert values == sorted(values, reverse=True)

    # ------------------ most_expensive ------------------
    def test_most_expensive(self, links, monkeypatch):
        def mock_get_imdb(ids, fields):
            return [[id_, ["Title"+str(id_)], ["$1,000,000"]]]
        monkeypatch.setattr(links, "get_imdb", mock_get_imdb)

        result = links.most_expensive(1)
        assert isinstance(result, dict)
        for k, v in result.items():
            assert isinstance(k, str)
            assert isinstance(v, int)

    # ------------------ most_profitable ------------------
    def test_most_profitable(self, links, monkeypatch):
        def mock_get_imdb(ids, fields):
            return [[id_, ["Title"+str(id_)], ["$500,000"], ["$1,500,000"]]]
        monkeypatch.setattr(links, "get_imdb", mock_get_imdb)

        result = links.most_profitable(1)
        assert isinstance(result, dict)
        for k, v in result.items():
            assert isinstance(k, str)
            assert isinstance(v, int)

    # ------------------ longest ------------------
    def test_longest(self, links, monkeypatch):
        def mock_get_imdb(ids, fields):
            return [[id_, ["Title"+str(id_)], ["Runtime", "120 min"]]]
        monkeypatch.setattr(links, "get_imdb", mock_get_imdb)

        result = links.longest(1)
        assert isinstance(result, dict)
        for k, v in result.items():
            assert isinstance(k, str)
            assert isinstance(v, int)

    # ------------------ top_cost_per_minute ------------------
    def test_top_cost_per_minute(self, links, monkeypatch):
        def mock_get_imdb(ids, fields):
            return [[id_, ["Title"+str(id_)], ["120 min"], ["$1,200,000"]]]
        monkeypatch.setattr(links, "get_imdb", mock_get_imdb)

        result = links.top_cost_per_minute(1)
        assert isinstance(result, dict)
        for k, v in result.items():
            assert isinstance(k, str)
            assert isinstance(v, float)

    # ------------------ find_info ------------------
    def test_find_info_returns_list(self, links):
        # Простая имитация BeautifulSoup без реального HTML
        class DummyTag:
            def __init__(self):
                self.parent = self
            def find_all(self, func):
                return [self]
            def get_text(self, strip=True):
                return "Director Name"

        class DummySoup:
            def find(self, string):
                return None
            def select(self, s):
                return [DummyTag()]

        result = links.find_info("director", DummySoup())
        assert isinstance(result, list)
        assert all(isinstance(x, str) for x in result)
    @pytest.fixture
    def movies(self):
        # Создаем тестовые данные вручную в виде CSV строки
        csv_content = [
            "movieId,title,genres",
            '1,"Movie A (2001)",Action|Comedy',
            '2,"Movie B (2002)",Drama',
            '3,"Movie C (2001)",Action|Drama|Thriller',
            '4,"Movie D (2003)",Comedy',
            '5,"Movie E (2001)",Action|Comedy|Drama'
        ]
        # Записываем во временный файл (без использования tempfile)
        file_path = "test_movies.csv"
        with open(file_path, "w", encoding="utf-8") as f:
            for line in csv_content:
                f.write(line + "\n")
        return Movies(file_path)

    # ------------------ dist_by_release ------------------
    def test_dist_by_release(self, movies):
        result = movies.dist_by_release()
        assert isinstance(result, dict)
        for k, v in result.items():
            assert isinstance(k, str)  # год как строка
            assert isinstance(v, int)
        values = list(result.values())
        assert values == sorted(values, reverse=True)

    # ------------------ dist_by_genres ------------------
    def test_dist_by_genres(self, movies):
        result = movies.dist_by_genres()
        assert isinstance(result, dict)
        for k, v in result.items():
            assert isinstance(k, str)
            assert isinstance(v, int)
        values = list(result.values())
        assert values == sorted(values, reverse=True)

    # ------------------ most_genres ------------------
    def test_most_genres(self, movies):
        n = 3
        result = movies.most_genres(n)
        assert isinstance(result, dict)
        assert len(result) == n
        for k, v in result.items():
            assert isinstance(k, str)
            assert isinstance(v, int)
        values = list(result.values())
        assert values == sorted(values, reverse=True)

    @pytest.fixture
    def ratings(self):
        # Создаем фиктивные CSV данные для теста
        # movies.csv
        movies_csv = "movies.csv"
        with open(movies_csv, "w", encoding="utf-8") as f:
            f.write("movieId,title,genres\n")
            f.write('1,Movie A,Action|Comedy\n')
            f.write('2,Movie B,Drama\n')
            f.write('3,Movie C,Action|Drama\n')

        # ratings.csv
        ratings_csv = "ratings.csv"
        with open(ratings_csv, "w", encoding="utf-8") as f:
            f.write("userId,movieId,rating,timestamp\n")
            f.write("10,1,4.5,1000000000\n")
            f.write("11,2,3.0,1000000500\n")
            f.write("10,3,5.0,1000001000\n")
            f.write("12,1,2.0,1000002000\n")

        # Создаем объект Ratings
        return Ratings(ratings_csv)

    # ------------------ Movies.dist_by_year ------------------
    def test_movies_dist_by_year(self, ratings):
        result = ratings.movies.dist_by_year()
        assert isinstance(result, dict)
        for k, v in result.items():
            assert isinstance(k, int)
            assert isinstance(v, int)
        values = list(result.values())
        # Проверка, что значения больше 0
        assert all(v > 0 for v in values)

    # ------------------ Movies.dist_by_rating ------------------
    def test_movies_dist_by_rating(self, ratings):
        result = ratings.movies.dist_by_rating()
        assert isinstance(result, dict)
        for k, v in result.items():
            assert isinstance(k, float)
            assert isinstance(v, int)
        values = list(result.values())
        assert all(v > 0 for v in values)

    # ------------------ Movies.top_by_num_of_ratings ------------------
    def test_movies_top_by_num_of_ratings(self, ratings):
        result = ratings.movies.top_by_num_of_ratings(2)
        assert isinstance(result, dict)
        assert len(result) == 2
        for k, v in result.items():
            assert isinstance(k, str)
            assert isinstance(v, int)
        values = list(result.values())
        assert values == sorted(values, reverse=True)

    # ------------------ Movies.top_by_ratings ------------------
    def test_movies_top_by_ratings(self, ratings):
        for metric in ['average', 'median']:
            result = ratings.movies.top_by_ratings(2, metric)
            assert isinstance(result, dict)
            for k, v in result.items():
                assert isinstance(k, str)
                assert isinstance(v, float)
            values = list(result.values())
            assert values == sorted(values, reverse=True)

    # ------------------ Movies.top_controversial ------------------
    def test_movies_top_controversial(self, ratings):
        result = ratings.movies.top_controversial(2)
        assert isinstance(result, dict)
        for k, v in result.items():
            assert isinstance(k, str)
            assert isinstance(v, float)
        values = list(result.values())
        assert values == sorted(values, reverse=True)

    # ------------------ Users.dist_by_num_of_ratings ------------------
    def test_users_dist_by_num_of_ratings(self, ratings):
        result = ratings.users.dist_by_num_of_ratings()
        assert isinstance(result, dict)
        for k, v in result.items():
            assert isinstance(k, int)
            assert isinstance(v, int)
        values = list(result.values())
        assert values == sorted(values)

    # ------------------ Users.dist_by_ratings ------------------
    def test_users_dist_by_ratings(self, ratings):
        for metric in ['average', 'median']:
            result = ratings.users.dist_by_ratings(metric)
            assert isinstance(result, dict)
            for k, v in result.items():
                assert isinstance(k, int)
                assert isinstance(v, float)
            values = list(result.values())
            assert values == sorted(values)

    # ------------------ Users.top_controversial ------------------
    def test_users_top_controversial(self, ratings):
        result = ratings.users.top_controversial(2)
        assert isinstance(result, dict)
        for k, v in result.items():
            assert isinstance(k, int)
            assert isinstance(v, float)
        values = list(result.values())
        assert values == sorted(values, reverse=True)
    @pytest.fixture
    def tags(self):
        # Создаем фиктивный CSV файл
        csv_content = [
            "userId,movieId,tag,timestamp",
            "header,line,to,skip",
            "1,1,funny movie,1000000000",
            "2,1,funny movie,1000000500",
            "3,2,action thriller,1000001000",
            "4,3,romantic comedy,1000002000",
            "5,3,funny movie,1000003000",
            "6,2,drama epic,1000004000",
            "7,1,action thriller,1000005000"
        ]

        file_path = "test_tags.csv"
        with open(file_path, "w", encoding="utf-8") as f:
            for line in csv_content:
                f.write(line + "\n")

        return Tags(file_path)

    # ------------------ create_list ------------------
    def test_create_list(self, tags):
        result = tags.create_list()
        assert isinstance(result, list)
        for tag in result:
            assert isinstance(tag, str)
        assert "funny movie" in result

    # ------------------ create_set ------------------
    def test_create_set(self, tags):
        result = tags.create_set()
        assert isinstance(result, set)
        for tag in result:
            assert isinstance(tag, str)
        assert "funny movie" in result

    # ------------------ most_words ------------------
    def test_most_words(self, tags):
        n = 2
        result = tags.most_words(n)
        assert isinstance(result, dict)
        assert len(result) <= n
        for tag, count in result.items():
            assert isinstance(tag, str)
            assert isinstance(count, int)
        values = list(result.values())
        assert values == sorted(values, reverse=True)

    # ------------------ longest ------------------
    def test_longest(self, tags):
        n = 3
        result = tags.longest(n)
        assert isinstance(result, list)
        assert len(result) <= n
        for tag in result:
            assert isinstance(tag, str)
        # Проверка сортировки по алфавиту (после сортировки внутри метода)
        assert result == sorted(result, key=str.lower)

    # ------------------ most_words_and_longest ------------------
    def test_most_words_and_longest(self, tags):
        n = 3
        result = tags.most_words_and_longest(n)
        assert isinstance(result, list)
        for tag in result:
            assert isinstance(tag, str)
        # Проверка, что результат — пересечение двух множеств
        longest = set(tags.longest(n))
        most_words = set(tags.most_words(n).keys())
        assert set(result) == longest & most_words

    # ------------------ most_popular ------------------
    def test_most_popular(self, tags):
        n = 2
        result = tags.most_popular(n)
        assert isinstance(result, dict)
        assert len(result) <= n
        for tag, count in result.items():
            assert isinstance(tag, str)
            assert isinstance(count, int)
        values = list(result.values())
        assert values == sorted(values, reverse=True)

    # ------------------ tags_with ------------------
    def test_tags_with(self, tags):
        word = "funny"
        result = tags.tags_with(word)
        assert isinstance(result, list)
        for tag in result:
            assert isinstance(tag, str)
            assert word in tag
        # Проверка сортировки по алфавиту
        assert result == sorted(result, key=str.lower)
