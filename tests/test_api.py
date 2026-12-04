from datetime import timedelta
from decimal import Decimal

import pytest
from django.utils.timezone import now
from django_scopes import scopes_disabled

from pretix.base.models import Event, Organizer


@pytest.fixture
def setup(db):
    with scopes_disabled():
        organizer = Organizer.objects.create(name="Test", slug="api-test")
        event = Event.objects.create(
            organizer=organizer,
            name="Test",
            slug="hall",
            date_from=now(),
            date_to=now() + timedelta(hours=1),
            plugins="pretix_seatingsale",
        )
        item = event.items.create(name="Ticket", default_price=Decimal("10.00"))
        for i in range(60):
            event.seats.create(
                seat_guid="g%02d" % i, seat_number=str(i), product=item,
                sorting_rank=i,
            )
        team = organizer.teams.create(name="Till", all_events=True)
        token = team.tokens.create(name="till")
    return event, item, token


URL = "/api/v1/organizers/api-test/events/hall/tepivo-seats/"


@pytest.mark.django_db
def test_all_seats_and_item_rules_in_one_response(client, setup):
    event, item, token = setup
    response = client.get(URL, HTTP_AUTHORIZATION="Token " + token.token)

    assert response.status_code == 200
    data = response.json()
    assert len(data["seats"]) == 60
    assert data["seats"][0]["product"] == item.pk
    assert data["seats"][0]["orderposition"] is None
    assert data["items"] == [{
        "id": item.pk,
        "require_voucher": False,
        "all_sales_channels": True,
        "limit_sales_channels": [],
    }]


@pytest.mark.django_db
def test_needs_a_token_and_the_enabled_plugin(client, setup):
    event, item, token = setup
    assert client.get(URL).status_code in (401, 403)

    with scopes_disabled():
        event.plugins = ""
        event.save()
    response = client.get(URL, HTTP_AUTHORIZATION="Token " + token.token)
    assert response.status_code == 404
