import json

from fastapi import HTTPException


async def post_for_json(url: str, headers: dict[str, str], body: str) -> dict:
    from js import AbortSignal, fetch  # ty: ignore[import-not-found]
    from pyodide.ffi import JsException, to_js

    try:
        response = await fetch(
            url,
            headers=to_js(headers),
            method="POST",
            body=body,
            redirect="manual",
            signal=AbortSignal.timeout(10000),
        )
        if response.status == 200:
            result = json.loads(await response.text())
            if isinstance(result, dict):
                return result
    except (JsException, ValueError):
        pass
    raise HTTPException(503)
