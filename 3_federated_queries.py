#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Федеративные SPARQL запросы к онтологии АМК с использованием DBpedia.

Использует SERVICE clause для получения дополнительных данных из DBpedia
и объединения с локальными данными Virtuoso.
"""

from SPARQLWrapper import SPARQLWrapper, CSV
import time
import csv
from io import StringIO


class FederatedQueries:
    """Класс для выполнения федеративных запросов с DBpedia."""

    def __init__(self, endpoint: str = "http://localhost:8890/sparql-auth"):
        self.endpoint = endpoint
        self.graph = "urn:graph:amk"

    def _execute_federated_query(self, query: str, title: str) -> str:
        """
        Выполнить федеративный SPARQL запрос с таймингом.

        Args:
            query: SPARQL запрос
            title: заголовок для вывода

        Returns:
            Результаты в формате CSV
        """
        start_time = time.time()
        sparql = SPARQLWrapper(self.endpoint)
        sparql.setHTTPAuth('DIGEST')
        sparql.setCredentials("dba", "admin")

        sparql.setQuery(query)
        print("------------------------------------------------")

        sparql.setReturnFormat(CSV)

        qres = sparql.query().convert().decode('utf-8')

        print("\n" + "="*70)
        print(f"  {title}")
        print("="*70 + "\n")
        # print(qres)

        return qres

    def _print_csv_table(self, csv_data: str, title: str) -> None:
        """Красиво вывести CSV результаты в виде таблицы."""
        print("\n" + "="*70)
        print(f"  {title}")
        print("="*70 + "\n")

        if not csv_data.strip():
            print("Результатов не найдено.")
            return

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
                    col_widths[i] = max(col_widths[i], len(cell[:60]))

        # Вывод заголовка
        header_line = " | ".join(h.ljust(col_widths[i]) for i, h in enumerate(headers))
        print(header_line)
        print("-" * len(header_line))

        # Вывод данных
        for row in data_rows:
            row_line = " | ".join(str(cell[:60]).ljust(col_widths[i]) for i, cell in enumerate(row))
            print(row_line)

        print(f"\nВсего записей: {len(data_rows)}\n")

    def query_1_exhibitions_with_dbpedia(self):
        """
        1. Открытые экспозиции с дополнительной информацией из DBpedia

        Федеративный запрос: Получает открытые экспозиции из локального графа
        и пытается найти соответствующие статьи в DBpedia по названию.
        """
        query = """
        PREFIX : <http://example.org/amk#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        PREFIX dbo: <http://dbpedia.org/ontology/>
        PREFIX dbr: <http://dbpedia.org/resource/>

        SELECT ?expName ?museumName ?count ?dbpediaLabel ?dbpediaComment
        FROM <urn:graph:amk>
        WHERE {
            ?exp a :Экспозиция ;
                 :название ?expName ;
                 :имеетСтатусЭкспозиции :СтатусОткрыта ;
                 :экспозицияВМузее ?museum ;
                 :количествоЭкспонатов ?count .
            ?museum :название ?museumName .

            SERVICE <http://dbpedia.org/sparql> {
                SELECT * FROM <http://dbpedia.org> WHERE {
                    ?dbpediaResource rdfs:label ?dbpediaLabel .
                    OPTIONAL { ?dbpediaResource rdfs:comment ?dbpediaComment . }
                    FILTER(LANG(?dbpediaLabel) = 'ru' && LANG(?dbpediaComment) = 'ru')
                    # Пытаемся найти соответствие по названию
                    FILTER(CONTAINS(LCASE(?dbpediaLabel), LCASE(?expName)))
                }
                LIMIT 1
            }
        }
        ORDER BY DESC(?count)
        """

        print("\n" + "="*70)
        print("🌐 ФЕДЕРАТИВНЫЙ ЗАПРОС 1: Экспозиции + DBpedia")
        print("="*70)
        print("\nОписание: Получение открытых экспозиций с ссылками на DBpedia")

        csv_data = self._execute_federated_query(query, "1️⃣  Экспозиции с данными из DBpedia")
        self._print_csv_table(csv_data, "📊 Таблица: Экспозиции + DBpedia")

        return csv_data

    def query_2_routes_with_dbpedia_places(self):
        """
        2. Экскурсионные маршруты с географической информацией из DBpedia

        Федеративный запрос: Получает маршруты и пытается найти
        географическую информацию о связанных местах в DBpedia.
        """
        query = """
        PREFIX : <http://example.org/amk#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        PREFIX dbo: <http://dbpedia.org/ontology/>
        PREFIX geo: <http://www.w3.org/2003/01/geo/wgs84_pos#>

        SELECT DISTINCT ?excName ?routeName ?hallName ?distance ?dbpediaLabel ?abstract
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

            SERVICE <http://dbpedia.org/sparql> {
                SELECT * FROM <http://dbpedia.org> WHERE {
                    ?dbpediaResource rdfs:label ?dbpediaLabel .
                    OPTIONAL { ?dbpediaResource dbo:abstract ?abstract . }
                    FILTER(LANG(?dbpediaLabel) = 'ru' && LANG(?abstract) = 'ru')
                    FILTER(CONTAINS(LCASE(?dbpediaLabel), "пушкин") ||
                           CONTAINS(LCASE(?dbpediaLabel), "усадьба") ||
                           CONTAINS(LCASE(?dbpediaLabel), "музей"))
                }
                LIMIT 3
            }
        }
        ORDER BY ?excName ?hallName
        """

        print("\n" + "="*70)
        print("🌐 ФЕДЕРАТИВНЫЙ ЗАПРОС 2: Маршруты + DBpedia места")
        print("="*70)
        print("\nОписание: Получение маршрутов с географическими данными из DBpedia")

        csv_data = self._execute_federated_query(query, "2️⃣  Маршруты с данными из DBpedia")
        self._print_csv_table(csv_data, "📊 Таблица: Маршруты + DBpedia места")

        return csv_data

    def query_3_visitors_with_enrichment(self):
        """
        3. Посетители с билетами > 400 руб. с обогащением из DBpedia

        Федеративный запрос: Получает посетителей с дорогими билетами
        и добавляет культурный контекст из DBpedia.
        """
        query = """
        PREFIX : <http://example.org/amk#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        PREFIX dbo: <http://dbpedia.org/ontology/>
        PREFIX dbr: <http://dbpedia.org/resource/>

        SELECT ?visitorName ?ticketNumber ?eventName ?price ?culturalLabel ?description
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

            SERVICE <http://dbpedia.org/sparql> {
                SELECT * FROM <http://dbpedia.org> WHERE {
                    ?culturalResource rdfs:label ?culturalLabel .
                    OPTIONAL { ?culturalResource dbo:abstract ?description . }
                    FILTER(LANG(?culturalLabel) = 'ru')
                    FILTER(LANG(?description) = 'ru')
                    FILTER(CONTAINS(LCASE(?culturalLabel), "литература") ||
                           CONTAINS(LCASE(?culturalLabel), "пушкин") ||
                           CONTAINS(LCASE(?culturalLabel), "культура"))
                }
                LIMIT 2
            }
        }
        ORDER BY DESC(?price)
        """

        print("\n" + "="*70)
        print("🌐 ФЕДЕРАТИВНЫЙ ЗАПРОС 3: Посетители + культурный контекст")
        print("="*70)
        print("\nОписание: Посетители с дорогими билетами + культурный контекст из DBpedia")

        csv_data = self._execute_federated_query(query, "3️⃣  Посетители + культурный контекст DBpedia")
        self._print_csv_table(csv_data, "📊 Таблица: Посетители + DBpedia контекст")

        return csv_data

    def query_4_restorers_with_dbpedia(self):
        """
        4. Реставраторы и объекты с информацией из DBpedia

        Федеративный запрос: Получает реставраторов и их объекты,
        добавляет информацию о типах объектов из DBpedia.
        """
        query = """
        PREFIX : <http://example.org/amk#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        PREFIX dbo: <http://dbpedia.org/ontology/>
        PREFIX dbr: <http://dbpedia.org/resource/>

        SELECT ?restorerName ?objectName ?objectsCount ?dbpediaLabel ?dbpediaType
        FROM <urn:graph:amk>
        WHERE {
            ?restorer a :Реставратор ;
                      :ФИО ?restorerName ;
                      :реставрирует ?object .
            ?object :название ?objectName .

            SERVICE <http://dbpedia.org/sparql> {
                SELECT * FROM <http://dbpedia.org> WHERE {
                    ?dbpediaResource rdfs:label ?dbpediaLabel .
                    OPTIONAL { ?dbpediaResource a ?dbpediaType . }
                    FILTER(LANG(?dbpediaLabel) = 'ru')
                    FILTER(CONTAINS(LCASE(?dbpediaLabel), "рукопись") ||
                           CONTAINS(LCASE(?dbpediaLabel), "письмо") ||
                           CONTAINS(LCASE(?dbpediaLabel), "документ") ||
                           CONTAINS(LCASE(?dbpediaLabel), "стол"))
                }
                LIMIT 2
            }
        }
        GROUP BY ?restorerName ?objectName ?objectsCount ?dbpediaLabel ?dbpediaType
        ORDER BY DESC(?objectsCount) ?restorerName
        """

        print("\n" + "="*70)
        print("🌐 ФЕДЕРАТИВНЫЙ ЗАПРОС 4: Реставраторы + DBpedia типы объектов")
        print("="*70)
        print("\nОписание: Реставраторы и объекты с типами из DBpedia")

        csv_data = self._execute_federated_query(query, "4️⃣  Реставраторы + DBpedia типы")
        self._print_csv_table(csv_data, "📊 Таблица: Реставраторы + DBpedia")

        return csv_data

    def query_5_archive_with_dbpedia_pushkin(self):
        """
        5. Экспозиция "Архив" с информацией о Пушкине из DBpedia

        Федеративный запрос: Получает описание экспозиции "Архив"
        и объединяет с биографической информацией о Пушкине из DBpedia.
        """
        query = """
        PREFIX : <http://example.org/amk#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
        PREFIX dbo: <http://dbpedia.org/ontology/>
        PREFIX dbr: <http://dbpedia.org/resource/>

        SELECT ?expName ?openDate ?expCount ?pushkinLabel ?pushkinBirth ?pushkinAbstract
        FROM <urn:graph:amk>
        WHERE {
            ?exp a :Экспозиция ;
                 :название ?expName ;
                 :количествоЭкспонатов ?expCount .
            OPTIONAL { ?exp :датаОткрытия ?openDate . }

            SERVICE <http://dbpedia.org/sparql> {
                SELECT * FROM <http://dbpedia.org> WHERE {
                    dbr:Alexander_Pushkin rdfs:label ?pushkinLabel .
                    OPTIONAL { dbr:Alexander_Pushkin dbo:birthDate ?pushkinBirth . }
                    OPTIONAL { dbr:Alexander_Pushkin dbo:abstract ?pushkinAbstract . }
                    FILTER(LANG(?pushkinLabel) = 'ru' && LANG(?pushkinAbstract) = 'ru')
                }
            }
        }
        LIMIT 5
        """

        print("\n" + "="*70)
        print("🌐 ФЕДЕРАТИВНЫЙ ЗАПРОС 5: Архив + Пушкин из DBpedia")
        print("="*70)
        print("\nОписание: Экспозиция 'Архив' с биографией Пушкина из DBpedia")

        csv_data = self._execute_federated_query(query, "5️⃣  Архив + Пушкин (DBpedia)")
        self._print_csv_table(csv_data, "📊 Таблица: Архив + Пушкин")

        return csv_data

    def query_6_museum_enrichment(self):
        """
        6. Музеи с обогащённой информацией из DBpedia

        Федеративный запрос: Получает музеи из локального графа
        и находит соответствующие статьи в DBpedia с описанием.
        """
        query = """
        PREFIX : <http://example.org/amk#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        PREFIX dbo: <http://dbpedia.org/ontology/>
        PREFIX dbr: <http://dbpedia.org/resource/>

        SELECT ?museumName ?location ?dbpediaLabel ?abstract ?homepage
        FROM <urn:graph:amk>
        WHERE {
            ?museum a :МузейУсадьба ;
                    :название ?museumName .
            OPTIONAL { ?museum :расположенВ ?location . }

            SERVICE <http://dbpedia.org/sparql> {
                SELECT * FROM <http://dbpedia.org> WHERE {
                    ?dbpediaResource rdfs:label ?dbpediaLabel .
                    OPTIONAL { ?dbpediaResource dbo:abstract ?abstract . }
                    OPTIONAL { ?dbpediaResource dbo:homepage ?homepage . }
                    FILTER(LANG(?dbpediaLabel) = 'ru')
                    FILTER(LANG(?abstract) = 'ru')
                    FILTER(CONTAINS(LCASE(?dbpediaLabel), "пушкин") ||
                           CONTAINS(LCASE(?dbpediaLabel), "музей") ||
                           CONTAINS(LCASE(?dbpediaLabel), "усадьба"))
                }
                LIMIT 3
            }
        }
        """

        print("\n" + "="*70)
        print("🌐 ФЕДЕРАТИВНЫЙ ЗАПРОС 6: Музеи + DBpedia описание")
        print("="*70)
        print("\nОписание: Музеи с описанием и ссылками из DBpedia")

        csv_data = self._execute_federated_query(query, "6️⃣  Музеи + DBpedia описание")
        self._print_csv_table(csv_data, "📊 Таблица: Музеи + DBpedia")

        return csv_data

    def run_all_federated_queries(self):
        print("\n" + "="*70)
        print("🌐 ФЕДЕРАТИВНЫЕ SPARQL ЗАПРОСЫ С DBPEDIA")
        print("   Архитектурно-музейный комплекс + DBpedia")
        print("="*70)
        print("""
Важно: Для выполнения запросов требуется:
  • Доступ к интернету (для подключения к dbpedia.org)
  • Работающий Virtuoso SPARQL endpoint
        """)

        try:
            self.query_1_exhibitions_with_dbpedia()
            print("\n" + "-"*70 + "\n")

            self.query_2_routes_with_dbpedia_places()
            print("\n" + "-"*70 + "\n")

            self.query_3_visitors_with_enrichment()
            print("\n" + "-"*70 + "\n")

            self.query_4_restorers_with_dbpedia()
            print("\n" + "-"*70 + "\n")

            self.query_5_archive_with_dbpedia_pushkin()
            print("\n" + "-"*70 + "\n")

            self.query_6_museum_enrichment()

        except Exception as e:
            print(f"\n❌ Ошибка при выполнении федеративных запросов: {e}")
            print("\nВозможные причины:")
            print("  • Нет доступа к интернету")
            print("  • DBpedia SPARQL endpoint недоступен")
            import traceback
            traceback.print_exc()


def main():
    """Главная функция."""
    queries = FederatedQueries()

    try:
        queries.run_all_federated_queries()
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
