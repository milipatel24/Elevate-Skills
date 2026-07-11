from math import ceil


def paginate(
    page: int,
    limit: int,
    total_records: int
):
    total_pages = ceil(
        total_records / limit
    )

    return {
        "page": page,
        "limit": limit,
        "total_records": total_records,
        "total_pages": total_pages
    }