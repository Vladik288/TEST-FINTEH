"""Заполнение БД тестовыми данными."""
import asyncio

from sqlalchemy import text

from app.database import async_session
from app.models import Building, Activity, Organization, OrganizationPhone, organization_activities


async def seed():
    async with async_session() as db:
        # Проверяем, есть ли уже данные
        result = await db.execute(text("SELECT count(*) FROM buildings"))
        if result.scalar() > 0:
            print("Database already seeded, skipping.")
            return

        # === Здания ===
        buildings = [
            Building(id=1, address="г. Москва, ул. Ленина 1, офис 3", latitude=55.7558, longitude=37.6173),
            Building(id=2, address="г. Москва, ул. Блюхера 32/1", latitude=55.7601, longitude=37.6186),
            Building(id=3, address="г. Москва, Красная площадь 1", latitude=55.7539, longitude=37.6208),
            Building(id=4, address="г. Москва, ул. Тверская 10", latitude=55.7650, longitude=37.6060),
            Building(id=5, address="г. Москва, ул. Арбат 20", latitude=55.7520, longitude=37.5930),
        ]
        db.add_all(buildings)
        await db.flush()

        # === Деятельности (дерево, до 3 уровней) ===
        activities = [
            # Уровень 1
            Activity(id=1, name="Еда", parent_id=None),
            Activity(id=2, name="Автомобили", parent_id=None),
            Activity(id=3, name="IT услуги", parent_id=None),
            # Уровень 2
            Activity(id=4, name="Мясная продукция", parent_id=1),
            Activity(id=5, name="Молочная продукция", parent_id=1),
            Activity(id=6, name="Грузовые", parent_id=2),
            Activity(id=7, name="Легковые", parent_id=2),
            Activity(id=8, name="Разработка ПО", parent_id=3),
            # Уровень 3
            Activity(id=9, name="Запчасти", parent_id=7),
            Activity(id=10, name="Аксессуары", parent_id=7),
            Activity(id=11, name="Колбасы", parent_id=4),
        ]
        db.add_all(activities)
        await db.flush()

        # === Организации ===
        orgs = [
            Organization(id=1, name='ООО "Рога и Копыта"', building_id=1),
            Organization(id=2, name='ООО "Молочный мир"', building_id=2),
            Organization(id=3, name='АО "АвтоТрак"', building_id=3),
            Organization(id=4, name='ИП Иванов "Мясной дом"', building_id=1),
            Organization(id=5, name='ООО "ТехноСофт"', building_id=4),
            Organization(id=6, name='ООО "АвтоЗапчасти Плюс"', building_id=5),
            Organization(id=7, name='ООО "Фермерские продукты"', building_id=2),
        ]
        db.add_all(orgs)
        await db.flush()

        # === Телефоны ===
        phones = [
            OrganizationPhone(organization_id=1, phone="2-222-222"),
            OrganizationPhone(organization_id=1, phone="3-333-333"),
            OrganizationPhone(organization_id=2, phone="8-923-666-13-13"),
            OrganizationPhone(organization_id=2, phone="4-444-444"),
            OrganizationPhone(organization_id=3, phone="5-555-555"),
            OrganizationPhone(organization_id=4, phone="6-666-666"),
            OrganizationPhone(organization_id=4, phone="8-800-555-35-35"),
            OrganizationPhone(organization_id=5, phone="7-777-777"),
            OrganizationPhone(organization_id=6, phone="8-888-888"),
            OrganizationPhone(organization_id=6, phone="9-999-999"),
            OrganizationPhone(organization_id=7, phone="1-111-111"),
        ]
        db.add_all(phones)
        await db.flush()

        # === Связи организация-деятельность ===
        links = [
            {"organization_id": 1, "activity_id": 4},   # Рога и Копыта -> Мясная продукция
            {"organization_id": 1, "activity_id": 5},   # Рога и Копыта -> Молочная продукция
            {"organization_id": 2, "activity_id": 5},   # Молочный мир -> Молочная продукция
            {"organization_id": 3, "activity_id": 6},   # АвтоТрак -> Грузовые
            {"organization_id": 4, "activity_id": 4},   # Мясной дом -> Мясная продукция
            {"organization_id": 4, "activity_id": 11},  # Мясной дом -> Колбасы
            {"organization_id": 5, "activity_id": 8},   # ТехноСофт -> Разработка ПО
            {"organization_id": 6, "activity_id": 9},   # АвтоЗапчасти Плюс -> Запчасти
            {"organization_id": 6, "activity_id": 10},  # АвтоЗапчасти Плюс -> Аксессуары
            {"organization_id": 7, "activity_id": 4},   # Фермерские продукты -> Мясная продукция
            {"organization_id": 7, "activity_id": 5},   # Фермерские продукты -> Молочная продукция
        ]
        for link in links:
            await db.execute(organization_activities.insert().values(**link))

        await db.commit()
        print("Database seeded successfully with 5 buildings, 11 activities, 7 organizations.")


if __name__ == "__main__":
    asyncio.run(seed())
