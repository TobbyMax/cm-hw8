#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import random
import time
from typing import List, Dict, Tuple
from SPARQLWrapper import SPARQLWrapper, POST


class AMKDataGenerator:
    """Генератор данных для онтологии архитектурно-музейного комплекса."""

    PREFIXES = """
    PREFIX : <http://example.org/amk#>
    PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
    """

    # URI существующих объектов для связей
    MUSEUM_URI = ":УсадьбаПисателя"
    HALL_ARCHIVE_URI = ":ЗалАрхив"
    HALL_CABINET_URI = ":ЗалКабинет"

    # Данные для генерации
    EXCURSION_NAMES = [
        "Экскурсия «Пушкин и его век»",
        "Экскурсия «По следам поэта»",
        "Экскурсия «Архитектурные шедевры усадьбы»",
        "Экскурсия «Жизнь в XIX веке»",
        "Экскурсия «Литературное наследие»",
    ]

    VISITOR_NAMES = [
        ("Смирнов Иван Сергеевич", "smirnov@example.org", "+7-900-000-0001"),
        ("Воробьева Анна Ивановна", "vorobyeva@example.org", "+7-900-000-0002"),
        ("Козлов Петр Михайлович", "kozlov@example.org", "+7-900-000-0003"),
        ("Морозова Елена Викторовна", "morozova@example.org", "+7-900-000-0004"),
        ("Новиков Александр Олегович", "novikov@example.org", "+7-900-000-0005"),
    ]

    LECTURE_TOPICS = [
        ("Лекция «Творчество Пушкина»", "Творчество А.С. Пушкина", "студенты, преподаватели"),
        ("Лекция «История русской литературы»", "История развития русской литературы XIX века", "широкая публика"),
        ("Лекция «Архитектура и дизайн»", "Архитектурные стили в усадебном зодчестве", "архитекторы, дизайнеры"),
        ("Лекция «Быт XIX века»", "Повседневная жизнь дворянского сословия", "студенты"),
    ]

    EXHIBIT_DATA = [
        ("Портрет А.С. Пушкина", "холст, масло", 1835, "EXP-GEN-001", "хорошее"),
        ("Письмо А.А. Дельвигу", "бумага, чернила", 1824, "EXP-GEN-002", "удовлетворительное"),
        ("Чернильница из кабинета", "фарфор, бронза", 1830, "EXP-GEN-003", "хорошее"),
        ("Книга стихов Пушкина", "кожа, бумага", 1833, "EXP-GEN-004", "хорошее"),
        ("Медаль «За отвагу»", "золото, эмаль", 1825, "EXP-GEN-005", "отличное"),
    ]

    def __init__(self, endpoint: str = "http://localhost:8890/sparql-auth",
                 graph: str = "urn:graph:amk"):
        self.endpoint = endpoint
        self.graph = graph
        self.triples = []
        self.counter = {
            'excursion': 0,
            'visitor': 0,
            'lecture': 0,
            'exhibit': 0,
        }

    def _create_sparql_wrapper(self) -> SPARQLWrapper:
        sparql = SPARQLWrapper(self.endpoint)
        sparql.setHTTPAuth('DIGEST')
        sparql.setCredentials("dba", "admin")
        sparql.setMethod(POST)
        return sparql

    def _add_triple(self, subject: str, predicate: str, obj: str,
                    is_uri: bool = True, datatype: str = None) -> None:
        """
        Добавить RDF триплет в список.

        Args:
            subject: субъект (URI)
            predicate: предикат (URI)
            obj: объект (URI или литерал)
            is_uri: является ли объект URI
            datatype: тип данных (для литералов)
        """
        # Обернуть субъект в angle brackets если это URI
        subject_str = f"<{subject}>" if not subject.startswith('<') and not subject.startswith(':') else subject

        if is_uri:
            if obj.startswith(':'):
                obj_str = obj  # Префиксный URI
            elif not obj.startswith('<'):
                obj_str = f"<{obj}>"
            else:
                obj_str = obj
        elif datatype:
            obj_str = f'"{obj}"^^<{datatype}>'
        else:
            # Экранировать кавычки и специальные символы
            obj_escaped = obj.replace('\\', '\\\\').replace('"', '\\"')
            obj_str = f'"{obj_escaped}"'

        self.triples.append((subject_str, predicate, obj_str))

    def create_excursion(self, name: str, duration: int, cost: float,
                         max_group: int, language: str = "русский") -> str:
        """
        Создать новую экскурсию.

        Args:
            name: название экскурсии
            duration: продолжительность в минутах
            cost: стоимость в рублях
            max_group: максимальный размер группы
            language: язык проведения

        Returns:
            URI новой экскурсии
        """
        self.counter['excursion'] += 1
        exc_id = f"ЭкскурсияГен{self.counter['excursion']}"
        exc_uri = f":{exc_id}"

        # Тип
        self._add_triple(exc_uri, "rdf:type", ":Экскурсия", is_uri=True)

        # Название
        self._add_triple(exc_uri, ":название", name,
                         is_uri=False, datatype="http://www.w3.org/2001/XMLSchema#string")

        # Продолжительность
        self._add_triple(exc_uri, ":длительностьМин", str(duration),
                         is_uri=False, datatype="http://www.w3.org/2001/XMLSchema#integer")

        # Стоимость
        self._add_triple(exc_uri, ":стоимостьРуб", f"{cost:.2f}",
                         is_uri=False, datatype="http://www.w3.org/2001/XMLSchema#decimal")

        # Максимальный размер группы
        self._add_triple(exc_uri, ":максРазмерГруппы", str(max_group),
                         is_uri=False, datatype="http://www.w3.org/2001/XMLSchema#integer")

        # Язык
        self._add_triple(exc_uri, ":язык", language,
                         is_uri=False, datatype="http://www.w3.org/2001/XMLSchema#string")

        # Музей
        self._add_triple(exc_uri, ":проводитсяВ", self.MUSEUM_URI, is_uri=True)

        return exc_uri

    def create_visitor(self, name: str, email: str = None,
                       phone: str = None) -> str:
        """
        Создать нового посетителя.

        Args:
            name: полное имя
            email: адрес электронной почты
            phone: телефон

        Returns:
            URI нового посетителя
        """
        self.counter['visitor'] += 1
        vis_id = f"ПосетительГен{self.counter['visitor']}"
        vis_uri = f":{vis_id}"

        # Тип
        self._add_triple(vis_uri, "rdf:type", ":Посетитель", is_uri=True)

        # ФИО
        self._add_triple(vis_uri, ":ФИО", name,
                         is_uri=False, datatype="http://www.w3.org/2001/XMLSchema#string")

        # Email
        if email:
            self._add_triple(vis_uri, ":email", email,
                             is_uri=False, datatype="http://www.w3.org/2001/XMLSchema#string")

        # Телефон
        if phone:
            self._add_triple(vis_uri, ":телефон", phone,
                             is_uri=False, datatype="http://www.w3.org/2001/XMLSchema#string")

        return vis_uri

    def create_lecture(self, name: str, topic: str, duration: int,
                       cost: float, target_audience: str,
                       requires_registration: bool = False) -> str:
        """
        Создать новую лекцию.

        Args:
            name: название лекции
            topic: тема лекции
            duration: продолжительность в минутах
            cost: стоимость
            target_audience: целевая аудитория
            requires_registration: требуется ли регистрация

        Returns:
            URI новой лекции
        """
        self.counter['lecture'] += 1
        lec_id = f"ЛекцияГен{self.counter['lecture']}"
        lec_uri = f":{lec_id}"

        # Тип
        self._add_triple(lec_uri, "rdf:type", ":Лекция", is_uri=True)

        # Название
        self._add_triple(lec_uri, ":название", name,
                         is_uri=False, datatype="http://www.w3.org/2001/XMLSchema#string")

        # Тема
        self._add_triple(lec_uri, ":тема", topic,
                         is_uri=False, datatype="http://www.w3.org/2001/XMLSchema#string")

        # Продолжительность
        self._add_triple(lec_uri, ":длительностьМин", str(duration),
                         is_uri=False, datatype="http://www.w3.org/2001/XMLSchema#integer")

        # Стоимость
        self._add_triple(lec_uri, ":стоимостьРуб", f"{cost:.2f}",
                         is_uri=False, datatype="http://www.w3.org/2001/XMLSchema#decimal")

        # Целевая аудитория
        self._add_triple(lec_uri, ":целеваяАудитория", target_audience,
                         is_uri=False, datatype="http://www.w3.org/2001/XMLSchema#string")

        # Требуется регистрация
        reg_str = "true" if requires_registration else "false"
        self._add_triple(lec_uri, ":требуетсяРегистрация", reg_str,
                         is_uri=False, datatype="http://www.w3.org/2001/XMLSchema#boolean")

        # Музей
        self._add_triple(lec_uri, ":проводитсяВ", self.MUSEUM_URI, is_uri=True)

        return lec_uri

    def create_exhibit(self, name: str, material: str, year: int,
                       inventory_num: str, condition: str,
                       hall_uri: str = None) -> str:
        """
        Создать новый экспонат.

        Args:
            name: название экспоната
            material: материал
            year: год создания
            inventory_num: инвентарный номер
            condition: состояние
            hall_uri: URI зала

        Returns:
            URI нового экспоната
        """
        self.counter['exhibit'] += 1
        exh_id = f"ЭкспонатГен{self.counter['exhibit']}"
        exh_uri = f":{exh_id}"

        # Тип
        self._add_triple(exh_uri, "rdf:type", ":Экспонат", is_uri=True)

        # Название
        self._add_triple(exh_uri, ":название", name,
                         is_uri=False, datatype="http://www.w3.org/2001/XMLSchema#string")

        # Материал
        self._add_triple(exh_uri, ":материал", material,
                         is_uri=False, datatype="http://www.w3.org/2001/XMLSchema#string")

        # Год создания
        self._add_triple(exh_uri, ":годСоздания", str(year),
                         is_uri=False, datatype="http://www.w3.org/2001/XMLSchema#gYear")

        # Инвентарный номер
        self._add_triple(exh_uri, ":инвентарныйНомер", inventory_num,
                         is_uri=False, datatype="http://www.w3.org/2001/XMLSchema#string")

        # Состояние
        self._add_triple(exh_uri, ":состояние", condition,
                         is_uri=False, datatype="http://www.w3.org/2001/XMLSchema#string")

        # Зал
        if hall_uri:
            self._add_triple(exh_uri, ":расположенВЗале", hall_uri, is_uri=True)

        return exh_uri

    def _build_insert_query(self) -> str:
        """
        Построить SPARQL INSERT запрос из накопленных триплетов.
        """
        query = self.PREFIXES + f"INSERT DATA {{ GRAPH <{self.graph}> {{\n"

        for s, p, o in self.triples:
            query += f"  {s} {p} {o} .\n"

        query += "} }"
        return query

    def insert_data(self) -> bool:
        """
        Вставить все накопленные тройки в граф Virtuoso.

        Returns:
            True если успешно вставлено
        """
        if not self.triples:
            print("⚠️  Нет троек для вставки")
            return False

        start_time = time.time()
        sparql = self._create_sparql_wrapper()

        query = self._build_insert_query()
        sparql.setQuery(query)

        try:
            sparql.query()
            print(f"✅ Успешно вставлено {len(self.triples)} троек в граф {self.graph}")
            return True
        except Exception as e:
            print(f"❌ Ошибка вставки данных: {e}")
            return False

    def clear_triples(self) -> None:
        self.triples = []
        print("🗑️  Триплеты очищены")

    def generate_excursions(self, count: int = 3) -> List[str]:
        """
        Сгенерировать новые экскурсии.

        Args:
            count: количество экскурсий
        """
        print(f"\n🗺️  Генерирование {count} новых экскурсий...")
        exc_uris = []

        for i in range(count):
            name = self.EXCURSION_NAMES[i % len(self.EXCURSION_NAMES)]
            duration = random.randint(30, 120)
            cost = random.choice([250, 300, 350, 400, 500])
            max_group = random.randint(10, 25)

            exc_uri = self.create_excursion(
                name=f"{name} (Ген {i+1})",
                duration=duration,
                cost=cost,
                max_group=max_group
            )

            exc_uris.append(exc_uri)
            print(f"  ✓ Экскурсия: {name} ({duration} мин, {cost} руб)")

        return exc_uris

    def generate_visitors(self, count: int = 3) -> List[str]:
        """
        Сгенерировать новых посетителей.

        Args:
            count: количество посетителей
        """
        print(f"\n👥 Генерирование {count} новых посетителей...")
        vis_uris = []

        for i in range(count):
            name, email, phone = self.VISITOR_NAMES[i % len(self.VISITOR_NAMES)]

            vis_uri = self.create_visitor(
                name=f"{name} (Ген {i+1})",
                email=email,
                phone=phone
            )

            vis_uris.append(vis_uri)
            print(f"  ✓ Посетитель: {name} ({email})")

        return vis_uris

    def generate_lectures(self, count: int = 2) -> List[str]:
        """
        Сгенерировать новые лекции.

        Args:
            count: количество лекций
        """
        print(f"\n📚 Генерирование {count} новых лекций...")
        lec_uris = []

        for i in range(count):
            name, topic, audience = self.LECTURE_TOPICS[i % len(self.LECTURE_TOPICS)]
            duration = random.randint(45, 120)
            cost = random.choice([100, 150, 200, 250])

            lec_uri = self.create_lecture(
                name=f"{name} (Генерация {i+1})",
                topic=topic,
                duration=duration,
                cost=cost,
                target_audience=audience,
                requires_registration=(i % 2 == 0)
            )

            lec_uris.append(lec_uri)
            print(f"  ✓ Лекция: {name} ({duration} мин, {cost} руб)")

        return lec_uris

    def generate_exhibits(self, count: int = 3, hall_uri: str = None) -> List[str]:
        """
        Сгенерировать новые экспонаты.

        Args:
            count: количество экспонатов
            hall_uri: URI зала для размещения
        """
        print(f"\n🖼️  Генерирование {count} новых экспонатов...")
        exh_uris = []

        for i in range(count):
            name, material, year, inv_num, condition = self.EXHIBIT_DATA[i % len(self.EXHIBIT_DATA)]

            exh_uri = self.create_exhibit(
                name=f"{name} (Ген {i+1})",
                material=material,
                year=year,
                inventory_num=f"{inv_num}-{i+1:03d}",
                condition=condition,
                hall_uri=hall_uri
            )

            exh_uris.append(exh_uri)
            print(f"  ✓ Экспонат: {name} ({year} г., {condition})")

        return exh_uris

    def generate_all(self, excursions: int = 3, visitors: int = 3,
                     lectures: int = 2, exhibits: int = 3) -> Dict[str, List[str]]:
        """
        Сгенерировать все типы объектов.

        Args:
            excursions: количество экскурсий
            visitors: количество посетителей
            lectures: количество лекций
            exhibits: количество экспонатов
        """
        print("\n" + "="*70)
        print("🚀 ГЕНЕРАЦИЯ ДАННЫХ ДЛЯ ОНТОЛОГИИ АМК")
        print("="*70)

        results = {}

        # Генерировать объекты
        results['excursions'] = self.generate_excursions(excursions)
        results['visitors'] = self.generate_visitors(visitors)
        results['lectures'] = self.generate_lectures(lectures)
        results['exhibits'] = self.generate_exhibits(exhibits, self.HALL_ARCHIVE_URI)

        # Итоговая статистика
        print("\n" + "="*70)
        print("📊 СТАТИСТИКА ГЕНЕРАЦИИ")
        print("="*70)
        print(f"  Экскурсий: {len(results['excursions'])}")
        print(f"  Посетителей: {len(results['visitors'])}")
        print(f"  Лекций: {len(results['lectures'])}")
        print(f"  Экспонатов: {len(results['exhibits'])}")
        print(f"  Всего троек: {len(self.triples)}")

        return results

    def load_to_virtuoso(self) -> bool:
        """
        Загрузить сгенерированные данные в Virtuoso.

        Returns:
            True если успешно загружено
        """
        print("\n" + "="*70)
        print("📥 ЗАГРУЗКА ДАННЫХ В VIRTUOSO")
        print("="*70)

        success = self.insert_data()

        if success:
            print("\n✅ Данные успешно загружены в граф Virtuoso")
        else:
            print("\n❌ Ошибка загрузки данных в Virtuoso")

        return success


def main():
    print("="*70)
    print("ГЕНЕРАЦИЯ ДАННЫХ АМК")
    print("="*70)

    # Создать генератор
    generator = AMKDataGenerator()

    try:
        # Сгенерировать все типы объектов
        results = generator.generate_all(
            excursions=3,
            visitors=3,
            lectures=2,
            exhibits=3
        )

        # Загрузить данные в Virtuoso
        generator.load_to_virtuoso()

    except Exception as e:
        print(f"\n❌ Ошибка при генерации данных: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
