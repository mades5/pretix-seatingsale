pretix Seating Sale
===================

Interactive seat selection in the pretix shop for self-hosted instances.

This plugin connects to the ``render_seating_plan`` signal and draws the
event's seating plan as a clickable map. Buyers pick a free seat and it is
added to their cart with the product mapped to that seat's category.

For tills it also offers a read-only API route that returns all seats of an
event or date, with the sales rules of their products, in one response (the
event must have the plugin enabled; same token and permissions as ``seats/``)::

    GET /api/v1/organizers/<organizer>/events/<event>/tepivo-seats/
    GET /api/v1/organizers/<organizer>/events/<event>/subevents/<id>/tepivo-seats/

Released under the terms of the Apache License 2.0.
