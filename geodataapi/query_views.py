from django.views.decorators.http import require_safe

from .places import DEFAULT_SOURCE, OFFICIAL_REFERENCES, indexes, places
from .views import answer, not_found


def value(request, key, default="", cap=120):
    values = request.GET.getlist(key)
    if len(values) > 1 or (values and len(values[0]) > cap):
        raise ValueError("invalid_filter")
    return values[0] if values else default


@require_safe
def source_list(request):
    sources = sorted(indexes().values(), key=lambda index: index.source["id"] != DEFAULT_SOURCE)
    return answer({"defaultSource": DEFAULT_SOURCE, "sources": [index.source for index in sources],
                   "referenceLinks": OFFICIAL_REFERENCES})


@require_safe
def place_list(request):
    try:
        source = indexes().get(value(request, "source", DEFAULT_SOURCE, 45))
        if not source:
            return not_found()
        parent = value(request, "parent", cap=110) or None
        if parent and parent not in source.items:
            return not_found()
        kind = value(request, "type", cap=20)
        query = value(request, "q", cap=80)
        size_text = value(request, "limit", "50" if source.source["id"] == DEFAULT_SOURCE else "25", 3)
        if not size_text.isascii() or not size_text.isdigit() or not 1 <= int(size_text) <= 100:
            raise ValueError("invalid_limit")
        data = places(source, parent, kind, query, int(size_text), value(request, "cursor", cap=64),
                      value(request, "zone", cap=12))
    except ValueError as err:
        return answer({"error": str(err)}, 400)
    return answer(data)


@require_safe
def place_detail(request, place_id):
    try:
        source = indexes().get(value(request, "source", DEFAULT_SOURCE, 45))
    except ValueError:
        return answer({"error": "invalid_filter"}, 400)
    if not source or place_id not in source.items:
        return not_found()
    return answer({"source": source.source["id"], "version": source.source["version"],
                   "place": source.view(source.items[place_id]),
                   "path": [source.view(p) for p in source.breadcrumb(place_id)],
                   "notice": source.notice(place_id)})
