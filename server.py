import argparse
import asyncio
import json
from typing import Any, Dict

from aiohttp import web

from renderer.painter.DynamicPicGenerator import DynamicPicGenerator


def extract_card(payload: Dict[str, Any]) -> Dict[str, Any]:
    """从请求体中提取 card 对象"""
    if not isinstance(payload, dict):
        raise ValueError("请求体必须是 JSON 对象")
    
    card = payload.get("card")
    if not isinstance(card, dict):
        raise ValueError("请求体必须包含 card 字段且为对象")
    
    # 验证 card 结构
    if "desc" not in card or "card" not in card or "display" not in card:
        raise ValueError("card 必须包含 desc、card、display 字段")
    
    return card


async def handle_render(request: web.Request) -> web.Response:
    try:
        payload = await request.json()
        
        # 提取 card
        card = extract_card(payload)
        
        # 获取 cookie（必要）
        cookie = payload.get("cookie")
        if not cookie:
            return web.json_response({"code": 400, "message": "缺少必要字段 cookie"}, status=400)
        
        image_base64 = await DynamicPicGenerator.generate(card, cookie)
        
        return web.json_response({
            "code": 0,
            "message": "OK",
            "data": {
                "base64": image_base64
            }
        })
    except json.JSONDecodeError:
        return web.json_response({"code": 400, "message": "请求体不是合法 JSON"}, status=400)
    except ValueError as ex:
        return web.json_response({"code": 400, "message": str(ex)}, status=400)
    except Exception as ex:
        return web.json_response({"code": 500, "message": str(ex)}, status=500)


async def handle_health(_: web.Request) -> web.Response:
    return web.json_response({"code": 0, "message": "OK"})


def build_app() -> web.Application:
    app = web.Application()
    app.router.add_get("/health", handle_health)
    app.router.add_post("/render", handle_render)
    return app


def main():
    parser = argparse.ArgumentParser(description="BiliNexus 动态渲染独立服务")
    parser.add_argument("--port", type=int, default=6012, help="HTTP 服务端口（默认：6012）")
    args = parser.parse_args()

    app = build_app()
    web.run_app(app, host="0.0.0.0", port=args.port)


if __name__ == "__main__":
    main()