from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse
from . import links_service
from .db import get_conn
from .cache import get_redis
from . import schemas


router = APIRouter()


@router.get("/{code}")
async def redirect(code: str, conn=Depends(get_conn), redis=Depends(get_redis)):
    try:
        long_url = await links_service.get_link_by_code(code, conn, redis)
    except links_service.UrlNotFound:
        raise HTTPException(status_code=404, detail="Link not found")

    await links_service.record_click(code, redis)

    return RedirectResponse(url=long_url, status_code=302)


@router.post("/links", status_code=201, response_model=schemas.LinkResponse, response_model_by_alias=True)
async def create_link(body: schemas.CreateLinkRequest, conn=Depends(get_conn), redis=Depends(get_redis)):
    link = await links_service.create_new_link(str(body.long_url), body.campaign_id, conn, redis)

    return schemas.LinkResponse(
        code=link["code"],
        short_url=f"https://sho.rt/{link['code']}",
        long_url=link["long_url"],
        campaign_id=link["campaign_id"]
    )


@router.get("/links/{code}/stats", response_model=schemas.StatsResponse, response_model_by_alias=True)
async def link_stats(code: str, conn=Depends(get_conn)):
    try:
        stats = await links_service.get_link_stats(code, conn)
    except links_service.UrlNotFound:
        raise HTTPException(status_code=404, detail="Link not found")

    return schemas.StatsResponse(code=stats["code"], clicks=stats["clicks"], updated_at=stats["updated_at"])
