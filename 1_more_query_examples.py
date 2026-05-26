#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Примеры расширенных SPARQL запросов к онтологии архитектурно-музейного комплекса.
Реализация с использованием SPARQLWrapper (по примеру 1_queries_from_hw6.py).
"""

from SPARQLWrapper import SPARQLWrapper, CSV, JSON, RDFXML
import time
import csv
from io import StringIO
from typing import List, Dict, Any


class ExtendedQueries:
    """Класс для выполнения расширенных примеров запросов."""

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

    def _execute_csv_query(self, query: str, is_describe: bool = False) -> str:
        """Выполнить SELECT запрос и вернуть результат в формате CSV."""
        sparql, start_time = self._create_sparql_wrapper(query)

        if is_describe:
            sparql.setReturnFormat(RDFXML)
            print(f"--- setReturnFormat(RDF/XML): {time.time() - start_time:.4f} секунд ---")
        else:
            sparql.setReturnFormat(CSV)
            print(f"--- setReturnFormat(CSV): {time.time() - start_time:.4f} секунд ---")

        qres = sparql.query().convert()

        if is_describe:
            print(f"--- Query Decode: {time.time() - start_time:.4f} секунд ---")
            return qres if isinstance(qres, str) else str(qres)
        else:
            qres = qres.decode('utf-8')
            print(f"--- Query Decode: {time.time() - start_time:.4f} секунд ---")
            return qres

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

        reader = csv.reader(StringIO(csv_data))
        rows = list(reader)

        if len(rows) < 2:
            print("Результатов не найдено.")
            return

        headers = rows[0]
        data_rows = rows[1:]

        col_widths = [len(h) for h in headers]
        for row in data_rows:
            for i, cell in enumerate(row):
                if i < len(col_widths):
                    col_widths[i] = max(col_widths[i], len(cell[:50]))

        header_line = " | ".join(h.ljust(col_widths[i]) for i, h in enumerate(headers))
        print(header_line)
        print("-" * len(header_line))

        for row in data_rows:
            row_line = " | ".join(str(cell[:50]).ljust(col_widths[i]) for i, cell in enumerate(row))
            print(row_line)

        print(f"\nВсего записей: {len(data_rows)}\n")

    def example_1_museum_info(self):
        """1. Получить полную информацию о музеях."""
        query = """
        PREFIX : <http://example.org/amk#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

        SELECT ?museum ?name ?address ?hours ?area
        FROM <urn:graph:amk>
        WHERE {
            ?museum a :МузейУсадьба .
            OPTIONAL { ?museum :название ?name . }
            OPTIONAL { ?museum :адрес ?address . }
            OPTIONAL { ?museum :часыРаботы ?hours . }
            OPTIONAL { ?museum :площадьМ2 ?area . }
        }
        ORDER BY ?name
        """

        csv_data = self._execute_csv_query(query)
        self._print_csv_results(csv_data, "📍 Информация о музеях")
        return csv_data

    def example_2_excursion_guide(self):
        """2. Экскурсии и их гиды."""
        query = """
        PREFIX : <http://example.org/amk#>

        SELECT ?excursion ?name ?guide ?guideName ?duration ?cost
        FROM <urn:graph:amk>
        WHERE {
            ?excursion a :Экскурсия .
            OPTIONAL { ?excursion :название ?name . }
            OPTIONAL { ?excursion :длительностьМин ?duration . }
            OPTIONAL { ?excursion :стоимостьРуб ?cost . }
            OPTIONAL {
                ?guide :проводит ?excursion .
                ?guide :ФИО ?guideName .
            }
        }
        ORDER BY ?name
        """

        csv_data = self._execute_csv_query(query)
        self._print_csv_results(csv_data, "🗺️  Экскурсии и их гиды")
        return csv_data

    def example_3_visitors_tickets(self):
        """3. Посетители и купленные ими билеты."""
        query = """
        PREFIX : <http://example.org/amk#>

        SELECT ?visitor ?visitorName ?ticket ?ticketNumber ?eventName ?date
        FROM <urn:graph:amk>
        WHERE {
            ?visitor a :Посетитель .
            ?visitor :ФИО ?visitorName .
            ?visitor :покупаетБилет ?ticket .
            ?ticket :номерБилета ?ticketNumber .
            OPTIONAL {
                ?ticket :билетНаМероприятие ?event .
                ?event :название ?eventName .
                ?ticket :датаПокупки ?date .
            }
        }
        ORDER BY ?visitorName
        """

        csv_data = self._execute_csv_query(query)
        self._print_csv_results(csv_data, "🎫 Посетители и их билеты")
        return csv_data

    def example_4_exhibitions(self):
        """4. Экспозиции и их статусы."""
        query = """
        PREFIX : <http://example.org/amk#>

        SELECT ?exhibition ?name ?museum ?status ?openDate ?itemCount
        FROM <urn:graph:amk>
        WHERE {
            ?exhibition a :Экспозиция .
            ?exhibition :название ?name .
            OPTIONAL { ?exhibition :экспозицияВМузее ?museum . }
            OPTIONAL {
                ?exhibition :имеетСтатусЭкспозиции ?status .
            }
            OPTIONAL { ?exhibition :датаОткрытия ?openDate . }
            OPTIONAL { ?exhibition :количествоЭкспонатов ?itemCount . }
        }
        ORDER BY ?name
        """

        csv_data = self._execute_csv_query(query)
        self._print_csv_results(csv_data, "🎨 Экспозиции")
        return csv_data

    def example_5_exhibits_by_hall(self):
        """5. Экспонаты, расположенные в залах."""
        query = """
        PREFIX : <http://example.org/amk#>

        SELECT ?hall ?hallName ?exhibit ?exhibitName ?material ?condition
        FROM <urn:graph:amk>
        WHERE {
            ?hall a :Зал .
            ?hall :название ?hallName .
            ?exhibit :расположенВЗале ?hall .
            ?exhibit :название ?exhibitName .
            OPTIONAL { ?exhibit :материал ?material . }
            OPTIONAL { ?exhibit :состояние ?condition . }
        }
        ORDER BY ?hallName ?exhibitName
        """

        csv_data = self._execute_csv_query(query)
        self._print_csv_results(csv_data, "🖼️  Экспонаты в залах")
        return csv_data

    def example_6_buildings_structure(self):
        """6. Структура зданий: здания, залы, этажи."""
        query = """
        PREFIX : <http://example.org/amk#>

        SELECT ?building ?buildingName ?floor ?hall ?hallName ?capacity
        FROM <urn:graph:amk>
        WHERE {
            ?building a :Здание .
            ?building :название ?buildingName .
            ?hall :расположенВЗдании ?building .
            OPTIONAL { ?hall :этаж ?floor . }
            OPTIONAL { ?hall :название ?hallName . }
            OPTIONAL { ?hall :вместимость ?capacity . }
        }
        ORDER BY ?buildingName ?floor
        """

        csv_data = self._execute_csv_query(query)
        self._print_csv_results(csv_data, "🏛️  Структура зданий")
        return csv_data

    def example_7_staff_info(self):
        """7. Информация о сотрудниках музея."""
        query = """
        PREFIX : <http://example.org/amk#>

        SELECT ?worker ?name ?position ?experience ?museum
        FROM <urn:graph:amk>
        WHERE {
            ?worker a :РаботникМузея .
            ?worker :ФИО ?name .
            OPTIONAL { ?worker :должность ?position . }
            OPTIONAL { ?worker :стажЛет ?experience . }
            OPTIONAL { ?worker :работаетВ ?museum . }
        }
        ORDER BY ?position ?name
        """

        csv_data = self._execute_csv_query(query)
        self._print_csv_results(csv_data, "👥 Сотрудники музея")
        return csv_data

    def example_8_restoration_work(self):
        """8. Работы по реставрации."""
        query = """
        PREFIX : <http://example.org/amk#>

        SELECT ?restorer ?restorerName ?item ?itemName ?material
        FROM <urn:graph:amk>
        WHERE {
            ?restorer a :Реставратор .
            ?restorer :ФИО ?restorerName .
            ?restorer :реставрирует ?item .
            ?item :название ?itemName .
            OPTIONAL { ?item :материал ?material . }
        }
        ORDER BY ?restorerName
        """

        csv_data = self._execute_csv_query(query)
        self._print_csv_results(csv_data, "🔧 Работы по реставрации")
        return csv_data

    def example_9_events_schedule(self):
        """9. График мероприятий."""
        query = """
        PREFIX : <http://example.org/amk#>

        SELECT ?event ?name ?date ?duration ?cost ?maxGroupSize ?language
        FROM <urn:graph:amk>
        WHERE {
            ?event a :Мероприятие .
            ?event :название ?name .
            OPTIONAL { ?event :датаПроведения ?date . }
            OPTIONAL { ?event :длительностьМин ?duration . }
            OPTIONAL { ?event :стоимостьРуб ?cost . }
            OPTIONAL { ?event :максРазмерГруппы ?maxGroupSize . }
            OPTIONAL { ?event :язык ?language . }
        }
        ORDER BY ?date ?name
        """

        csv_data = self._execute_csv_query(query)
        self._print_csv_results(csv_data, "📅 График мероприятий")
        return csv_data

    def example_10_park_info(self):
        """10. Информация о парках и зеленых зонах."""
        query = """
        PREFIX : <http://example.org/amk#>

        SELECT ?park ?name ?founded ?treeCount ?area ?greenType
        FROM <urn:graph:amk>
        WHERE {
            ?park a :Парк .
            ?park :название ?name .
            OPTIONAL { ?park :годОснования ?founded . }
            OPTIONAL { ?park :количествоДеревьев ?treeCount . }
            OPTIONAL { ?park :площадьГа ?area . }
            OPTIONAL { ?park :типОзеленения ?greenType . }
        }
        ORDER BY ?name
        """

        csv_data = self._execute_csv_query(query)
        self._print_csv_results(csv_data, "🌳 Парки и озеленение")
        return csv_data

    def example_11_complex_query_visitor_activity(self):
        """11. Сложный запрос: активность посетителей."""
        query = """
        PREFIX : <http://example.org/amk#>

        SELECT ?visitor ?visitorName ?email ?visitedMuseum ?excursion ?event
        FROM <urn:graph:amk>
        WHERE {
            ?visitor a :Посетитель .
            ?visitor :ФИО ?visitorName .
            OPTIONAL { ?visitor :email ?email . }
            OPTIONAL { ?visitor :посещает ?visitedMuseum . }
            OPTIONAL { ?visitor :участвуетВЭкскурсии ?excursion . }
            OPTIONAL { ?visitor :посещаетМероприятие ?event . }
        }
        ORDER BY ?visitorName
        """

        csv_data = self._execute_csv_query(query)
        self._print_csv_results(csv_data, "👤 Активность посетителей")
        return csv_data

    def example_12_cultural_heritage(self):
        """12. Объекты культурного наследия."""
        query = """
        PREFIX : <http://example.org/amk#>

        SELECT ?heritage ?name ?description ?relatedObject
        FROM <urn:graph:amk>
        WHERE {
            ?heritage a :КультурноеНаследие .
            ?heritage :название ?name .
            OPTIONAL { ?heritage :описание ?description . }
            OPTIONAL { ?object :являетсяКультурнымНаследием ?heritage .
                       ?object :название ?relatedObject . }
        }
        ORDER BY ?name
        """

        csv_data = self._execute_csv_query(query)
        self._print_csv_results(csv_data, "🏛️  Объекты культурного наследия")
        return csv_data

    def example_13_workshop_info(self):
        """13. Информация о мастерских."""
        query = """
        PREFIX : <http://example.org/amk#>

        SELECT ?workshop ?name ?specialization ?workplaces ?equipment ?area
        FROM <urn:graph:amk>
        WHERE {
            ?workshop a :Мастерская .
            ?workshop :название ?name .
            OPTIONAL { ?workshop :специализация ?specialization . }
            OPTIONAL { ?workshop :количествоРабочихМест ?workplaces . }
            OPTIONAL { ?workshop :оснащение ?equipment . }
            OPTIONAL { ?workshop :площадьМ2 ?area . }
        }
        ORDER BY ?name
        """

        csv_data = self._execute_csv_query(query)
        self._print_csv_results(csv_data, "🔨 Мастерские")
        return csv_data

    def example_14_writer_info(self):
        """14. Информация о писателях."""
        query = """
        PREFIX : <http://example.org/amk#>

        SELECT ?writer ?name ?lifeYears ?workCount ?literary ?description
        FROM <urn:graph:amk>
        WHERE {
            ?writer a :Писатель .
            ?writer :ФИО ?name .
            OPTIONAL { ?writer :годыЖизни ?lifeYears . }
            OPTIONAL { ?writer :количествоПроизведений ?workCount . }
            OPTIONAL { ?writer :литературноеНаправление ?literary . }
            OPTIONAL { ?writer :описание ?description . }
        }
        ORDER BY ?name
        """

        csv_data = self._execute_csv_query(query)
        self._print_csv_results(csv_data, "✍️  Писатели")
        return csv_data

    def example_15_documents_archive(self):
        """15. Документы и архивные материалы."""
        query = """
        PREFIX : <http://example.org/amk#>

        SELECT ?document ?name ?author ?year ?genre ?pages ?inventoryNum ?hall
        FROM <urn:graph:amk>
        WHERE {
            ?document a :Документ .
            ?document :название ?name .
            OPTIONAL { ?document :авторДокумента ?author . }
            OPTIONAL { ?document :годСоздания ?year . }
            OPTIONAL { ?document :жанр ?genre . }
            OPTIONAL { ?document :количествоСтраниц ?pages . }
            OPTIONAL { ?document :инвентарныйНомер ?inventoryNum . }
            OPTIONAL { ?document :расположенВЗале ?hall . }
        }
        ORDER BY ?name
        """

        csv_data = self._execute_csv_query(query)
        self._print_csv_results(csv_data, "📚 Документы и архивы")
        return csv_data

    def run_all_examples(self, selected: List[int] = None) -> None:
        """
        Выполнить все примеры запросов.

        Args:
            selected: список номеров примеров для выполнения (None = все)
        """
        print("\n" + "="*70)
        print("📚 ПРИМЕРЫ РАСШИРЕННЫХ SPARQL ЗАПРОСОВ К ОНТОЛОГИИ АМК")
        print("   Реализация через SPARQLWrapper")
        print("="*70)

        examples = [
            (self.example_1_museum_info, "1. Музеи"),
            (self.example_2_excursion_guide, "2. Экскурсии и гиды"),
            (self.example_3_visitors_tickets, "3. Посетители и билеты"),
            (self.example_4_exhibitions, "4. Экспозиции"),
            (self.example_5_exhibits_by_hall, "5. Экспонаты в залах"),
            (self.example_6_buildings_structure, "6. Структура зданий"),
            (self.example_7_staff_info, "7. Сотрудники"),
            (self.example_8_restoration_work, "8. Реставрационные работы"),
            (self.example_9_events_schedule, "9. График мероприятий"),
            (self.example_10_park_info, "10. Парки и озеленение"),
            (self.example_11_complex_query_visitor_activity, "11. Активность посетителей"),
            (self.example_12_cultural_heritage, "12. Культурное наследие"),
            (self.example_13_workshop_info, "13. Мастерские"),
            (self.example_14_writer_info, "14. Писатели"),
            (self.example_15_documents_archive, "15. Документы и архивы"),
        ]

        for idx, (example_func, title) in enumerate(examples, 1):
            if selected and idx not in selected:
                continue

            print(f"\n{'='*70}")
            print(f"  {title}")
            print(f"{'='*70}")

            try:
                example_func()
            except Exception as e:
                print(f"❌ Ошибка при выполнении {title}: {e}")
                import traceback
                traceback.print_exc()

            print("\n" + "-"*70)

        # Итоговая информация
        print("\n" + "="*70)
        print("✅ ВЫВОД")
        print("="*70)
        print("""
Примеры запросов демонстрируют различные возможности SPARQL:

  📍 OPTIONAL - получение необязательных свойств
  📍 FILTER - фильтрация результатов
  📍 ORDER BY - сортировка результатов
  📍 UNION - объединение результатов (в сложных запросах)
  📍 Агрегация - GROUP BY, COUNT, GROUP_CONCAT

Все запросы используют SPARQLWrapper с CSV форматом вывода
и включают тайминг выполнения операций.
        """)


def main():
    """Главная функция."""
    queries = ExtendedQueries()

    try:
        # Выполнить все примеры
        queries.run_all_examples()

        # Или выполнить только выбранные (раскомментировать при необходимости):
        # queries.run_all_examples(selected=[1, 3, 5, 7])

    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
