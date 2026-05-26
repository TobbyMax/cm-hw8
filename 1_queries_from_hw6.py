#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
SPARQL запросы из домашнего задания КМ_2 (модуль 4, задание 2)
Архитектурно-музейный комплекс

Задание включает 5 запросов для проверки различных аспектов онтологии:
1. Открытые экспозиции музея
2. Доступные экскурсионные маршруты
3. Посетители с билетами дороже 400 руб.
4. Объекты реставрации по каждому реставратору
5. Проверка наличия экспозиции свыше 50 экспонатов
"""

from SPARQLWrapper import SPARQLWrapper, CSV, JSON, RDFXML
import time
from rdflib import Graph


class HW6Queries:
    """Класс для выполнения запросов"""

    def __init__(self, endpoint: str = "http://localhost:8890/sparql-auth"):
        self.endpoint = endpoint
        self.graph = "urn:graph:amk"

    def _create_sparql_wrapper(self, query: str):
        """Создать и настроить SPARQLWrapper объект."""
        start_time = time.time()
        sparql = SPARQLWrapper(self.endpoint)
        sparql.setHTTPAuth('DIGEST')
        sparql.setCredentials("dba", "admin")

        sparql.setQuery(query)

        return sparql, start_time

    def _execute_csv_query(self, query: str) -> str:
        """Выполнить SELECT запрос и вернуть результат в формате CSV."""
        sparql, start_time = self._create_sparql_wrapper(query)
        sparql.setReturnFormat(CSV)

        response = sparql.query()
        qres = response.convert()
        qres = qres.decode('utf-8')
        return qres

    def _execute_rdfxml_query(self, query: str) -> str:
        """Выполнить DESCRIBE запрос и вернуть результат в формате RDF/XML."""
        sparql, start_time = self._create_sparql_wrapper(query)
        sparql.setReturnFormat(RDFXML)

        response = sparql.query()
        return response.response.read().decode('utf-8')

    def _print_rdf_describe(self, rdf_data: str, title: str) -> None:
        """Вывести результат DESCRIBE запроса в читаемом виде."""
        print("\n" + "=" * 70)
        print(f"  {title}")
        print("=" * 70 + "\n")

        g = Graph()
        g.parse(data=rdf_data, format="xml")

        if len(g) == 0:
            print("Результатов не найдено.")
            return

        # Собираем все триплы
        rows = []
        for s, p, o in g:
            rows.append({
                "subject": str(s),
                "predicate": str(p),
                "object": str(o)
            })

        # Выводим таблицу
        col_widths = [10, 10, 10]
        for row in rows:
            col_widths[0] = max(col_widths[0], len(row["subject"][:60]))
            col_widths[1] = max(col_widths[1], len(row["predicate"][:60]))
            col_widths[2] = max(col_widths[2], len(row["object"][:60]))

        header = "Subject".ljust(col_widths[0]) + " | " + \
                 "Predicate".ljust(col_widths[1]) + " | " + \
                 "Object".ljust(col_widths[2])
        print(header)
        print("-" * len(header))

        for row in rows:
            line = row["subject"][:60].ljust(col_widths[0]) + " | " + \
                   row["predicate"][:60].ljust(col_widths[1]) + " | " + \
                   row["object"][:60].ljust(col_widths[2])
            print(line)

        print(f"\nВсего триплетов: {len(rows)}\n")

    def _execute_ask_query(self, query: str) -> bool:
        """Выполнить ASK запрос и вернуть boolean результат."""
        sparql, start_time = self._create_sparql_wrapper(query)
        sparql.setReturnFormat(JSON)
        
        result = sparql.query().convert()
        return result.get("boolean", False)

    def _print_csv_results(self, csv_data: str, title: str) -> None:
        """Красиво вывести CSV результаты."""
        print("\n" + "=" * 70)
        print(f"  {title}")
        print("=" * 70 + "\n")

        if not csv_data.strip():
            print("Результатов не найдено.")
            return

        lines = csv_data.strip().split('\n')
        if len(lines) < 2:
            print("Результатов не найдено.")
            return

        # Парсим CSV
        import csv
        from io import StringIO
        reader = csv.reader(StringIO(csv_data))
        rows = list(reader)

        if len(rows) < 2:
            print("Результатов не найдено.")
            return

        headers = rows[0]
        data_rows = rows[1:]

        # Вычисляем ширину колонок
        col_widths = [len(h) for h in headers]
        for row in data_rows:
            for i, cell in enumerate(row):
                if i < len(col_widths):
                    col_widths[i] = max(col_widths[i], len(cell[:50]))

        # Вывод заголовка
        header_line = " | ".join(h.ljust(col_widths[i]) for i, h in enumerate(headers))
        print(header_line)
        print("-" * len(header_line))

        # Вывод данных
        for row in data_rows:
            row_line = " | ".join(str(cell[:50]).ljust(col_widths[i]) for i, cell in enumerate(row))
            print(row_line)

        print(f"\nВсего записей: {len(data_rows)}\n")

    def query_1_open_exhibitions(self):
        """
        1. Открытые экспозиции музея

        Естественный запрос: Какие экспозиции сейчас открыты для посещения,
        в каком музее они находятся и сколько экспонатов содержат?

        Ожидаемый результат: Список открытых экспозиций, название музея и
        количество экспонатов. Ожидаем увидеть «Архив», «Быт усадьбы»,
        «Кабинет А.С. Пушкина».
        """
        query = """
        PREFIX : <http://example.org/amk#>

        SELECT ?expName ?museumName ?count
        FROM <urn:graph:amk>
        WHERE {
            ?exp a :Экспозиция ;
                 :название ?expName ;
                 :имеетСтатусЭкспозиции :СтатусОткрыта ;
                 :экспозицияВМузее ?museum ;
                 :количествоЭкспонатов ?count .
            ?museum :название ?museumName .
        }
        ORDER BY DESC(?count)
        """

        csv_data = self._execute_csv_query(query)
        self._print_csv_results(csv_data, "1️⃣  Открытые экспозиции музея")

        return csv_data

    def query_2_accessible_routes(self):
        """
        2. Доступные экскурсионные маршруты

        Естественный запрос: Какие экскурсии проходят по маршрутам,
        доступным для маломобильных посетителей, и через какие залы
        проходит маршрут?

        Ожидаемый результат: Должна найтись экскурсия «Литературный маршрут»,
        потому что она связана с маршрутом по экспозициям. Этот маршрут
        доступен для маломобильных посетителей и проходит через зал
        «Архив» и зал «Кабинет писателя».
        """
        query = """
        PREFIX : <http://example.org/amk#>

        SELECT DISTINCT ?excName ?routeName ?hallName ?distance
        FROM <urn:graph:amk>
        WHERE {
            ?exc a :Экскурсия ;
                 :название ?excName ;
                 :имеетМаршрут ?route .
            ?route :название ?routeName ;
                   :доступностьДляМаломобильных true ;
                   :расстояниеКм ?distance .
            OPTIONAL {
                ?route :маршрутПроходитЧерезЗал ?hall .
                ?hall :название ?hallName .
            }
        }
        ORDER BY ?excName ?hallName
        """

        csv_data = self._execute_csv_query(query)
        self._print_csv_results(csv_data, "2️⃣  Доступные экскурсионные маршруты")

        return csv_data

    def query_3_expensive_tickets(self):
        """
        3. Посетители с билетами дороже 400 руб.

        Естественный запрос: Какие посетители купили билеты дороже 400 руб.,
        на какие мероприятия и по какой цене?

        Ожидаемый результат: Должны попасть Иванов и Петрова.
        Сидоров не должен попасть, потому что его билет стоит 200 руб.
        """
        query = """
        PREFIX : <http://example.org/amk#>

        SELECT ?visitorName ?ticketNumber ?eventName ?price
        FROM <urn:graph:amk>
        WHERE {
            ?visitor a :Посетитель ;
                     :ФИО ?visitorName ;
                     :покупаетБилет ?ticket .
            ?ticket :номерБилета ?ticketNumber ;
                    :билетНаМероприятие ?event ;
                    :стоимостьРуб ?price .
            ?event :название ?eventName .
            FILTER(?price > 400)
        }
        ORDER BY DESC(?price)
        """

        csv_data = self._execute_csv_query(query)
        self._print_csv_results(csv_data, "3️⃣  Посетители с билетами дороже 400 руб.")

        return csv_data

    def query_4_restoration_objects(self):
        """
        4. Объекты реставрации по каждому реставратору

        Естественный запрос: Какие реставраторы есть в музее,
        сколько объектов они реставрируют и какие именно объекты?

        Ожидаемый результат: Должны быть Никитин и Орлова.
        У каждого по одному объекту реставрации.
        """
        query = """
        PREFIX : <http://example.org/amk#>

        SELECT ?restorerName
               (COUNT(DISTINCT ?object) AS ?objectsCount)
               (GROUP_CONCAT(DISTINCT ?objectName; separator=", ") AS ?objects)
        FROM <urn:graph:amk>
        WHERE {
            ?restorer a :Реставратор ;
                      :ФИО ?restorerName ;
                      :реставрирует ?object .
            ?object :название ?objectName .
        }
        GROUP BY ?restorerName
        ORDER BY DESC(?objectsCount) ?restorerName
        """

        csv_data = self._execute_csv_query(query)
        self._print_csv_results(csv_data, "4️⃣  Объекты реставрации по каждому реставратору")

        return csv_data

    def query_5_exhibition_exists(self):
        """
        6. Наличие определенной экспозиции

        Естественный запрос: Есть ли в архитектурно-музейном комплексе
        экспозиция, насчитывающая свыше 50 экспонатов?

        Ожидаемый результат: Этот запрос должен вернуть истинный результат,
        из предыдущего запроса мы знаем, что в экспозиции "Архив" 56 экспонатов.

        Примечание: Запрос использует ASK и возвращает TRUE или FALSE.
        """
        query = """
        PREFIX : <http://example.org/amk#>

        ASK {
            ?exp a :Экспозиция ;
                 :имеетСтатусЭкспозиции :СтатусОткрыта ;
                 :количествоЭкспонатов ?count .
            FILTER(?count > 50)
        }
        """

        ask_result = self._execute_ask_query(query)

        print("\n" + "="*70)
        print("6️⃣  Наличие экспозиции свыше 50 экспонатов (ASK запрос)")
        print("="*70)

        # ASK запрос возвращает boolean результат
        if ask_result:
            print("\n✅ Результат: TRUE (логический истинно)")
        else:
            print("\n❌ Результат: FALSE (логический ложно)")

        return ask_result

    def run_all_queries(self):
        print("\n" + "="*70)
        print("SPARQL ЗАПРОСЫ ИЗ ДОМАШНЕГО ЗАДАНИЯ КМ 22.04")
        print("Архитектурно-музейный комплекс")
        print("="*70)

        self.query_1_open_exhibitions()

        self.query_2_accessible_routes()

        self.query_3_expensive_tickets()

        self.query_4_restoration_objects()

        self.query_5_exhibition_exists()


def main():
    queries = HW6Queries()

    try:
        queries.run_all_queries()
    except Exception as e:
        print(f"\n❌ Ошибка при выполнении запросов: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
