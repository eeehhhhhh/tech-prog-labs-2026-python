import pytest
from fastapi.testclient import TestClient

from labs.lab6.app import create_app


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(tmp_path / "heroes.json")) as client:
        yield client


def create_hero(client, name="Merlin"):
    response = client.post(
        "/api/v1/heroes",
        json={"name": name, "heroClassCode": "mage"}
    )
    assert response.status_code == 201
    return response.headers["Location"]


class TestGameApi:

    def test_create_and_read_hero(self, client):
        created = client.post(
            "/api/v1/heroes",
            json={
                "name": "Маг Артур",
                "heroClassCode": "mage"
            }
        )

        assert created.status_code == 201

        location = created.headers["Location"]

        assert location.startswith("/api/v1/heroes/%D0%9C")
        assert "%20" in location

        loaded = client.get(location)

        assert loaded.status_code == 200
        assert loaded.json() == created.json()
        assert loaded.json()["name"] == "Маг Артур"

        heroes = client.get("/api/v1/heroes")
        assert heroes.status_code == 200
        assert heroes.json() == [created.json()]

    def test_blank_name(self, client):
        response = client.post(
            "/api/v1/heroes",
            json={"name": " ", "heroClassCode": "mage"}
        )

        assert response.status_code == 400
        assert response.json()["code"] == "VALIDATION_ERROR"
        assert response.json()["fields"][0]["field"] == "name"

    def test_duplicate_hero(self, client):
        create_hero(client)

        response = client.post(
            "/api/v1/heroes",
            json={"name": "Merlin", "heroClassCode": "mage"}
        )

        assert response.status_code == 409
        assert response.json()["code"] == "HERO_NAME_TAKEN"

    def test_hero_not_found(self, client):
        response = client.get("/api/v1/heroes/Nobody")

        assert response.status_code == 404
        assert response.json()["code"] == "HERO_NOT_FOUND"

    def test_catalog(self, client):
        for endpoint in (
            "hero-classes",
            "locations",
            "tactics",
            "shop/items"
        ):
            response = client.get(f"/api/v1/{endpoint}")

            assert response.status_code == 200
            assert len(response.json()) > 0

    def test_invalid_index_keeps_item(self, client):
        location = create_hero(client)

        bought = client.post(
            f"{location}/purchases",
            json={"itemCode": "chainmail"}
        )

        assert bought.status_code == 200

        sale = client.post(
            f"{location}/sales",
            json={"inventoryIndex": 1}
        )

        assert sale.status_code == 400
        assert sale.json()["code"] == "INVALID_INVENTORY_INDEX"

        hero = client.get(location)

        assert hero.json() == bought.json()["hero"]
        assert hero.json()["inventory"][0]["item"]["code"] == "chainmail"

    def test_buy_equip_sell(self, client):
        location = create_hero(client)

        bought = client.post(
            f"{location}/purchases",
            json={"itemCode": "chainmail"}
        )

        assert bought.status_code == 200
        assert bought.json()["hero"]["gold"] == 10

        equipped = client.post(
            f"{location}/equipment-changes",
            json={"inventoryIndex": 0}
        )

        assert equipped.status_code == 200
        assert equipped.json()["hero"]["armor"]["code"] == "chainmail"

        sold = client.post(
            f"{location}/sales",
            json={"inventoryIndex": 0}
        )

        assert sold.status_code == 200
        assert sold.json()["hero"]["gold"] == 17
        assert sold.json()["hero"]["inventory"] == []

    def test_insufficient_gold(self, client):
        location = create_hero(client)

        response = client.post(
            f"{location}/purchases",
            json={"itemCode": "iron-sword"}
        )

        assert response.status_code == 409
        assert response.json()["code"] == "INSUFFICIENT_GOLD"

        hero = client.get(location).json()

        assert hero["gold"] == 50
        assert hero["inventory"] == []

    def test_expedition_and_journal(self, client):
        location = create_hero(client)

        response = client.post(
            f"{location}/expeditions",
            json={
                "locationCode": "forest",
                "tacticCode": "balanced"
            }
        )

        assert response.status_code == 200

        report = response.json()["expedition"]

        assert report["locationCode"] == "forest"
        assert report["battle"]["outcome"] in ("victory", "defeat")
        assert len(report["battle"]["events"]) > 0

        journal = client.get(f"{location}/expeditions")

        assert journal.status_code == 200
        assert journal.json() == [report]