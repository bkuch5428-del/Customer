import asyncio
import logging
import aiohttp
from info import PING_INTERVAL, URL

async def ping_server():
    retry_cooldown = max(PING_INTERVAL, 60)
    timeout = aiohttp.ClientTimeout(total=10, connect=5, sock_read=5)
    failure_logged = False

    while True:
        await asyncio.sleep(retry_cooldown)
        try:
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(URL) as resp:
                    logging.info("Pinged server with response: %s", resp.status)
            failure_logged = False
        except asyncio.CancelledError:
            raise
        except (aiohttp.ClientError, asyncio.TimeoutError) as error:
            if not failure_logged:
                logging.warning(
                    "Health check failed; retrying in %s seconds: %s",
                    retry_cooldown,
                    error,
                )
            failure_logged = True
        except Exception:
            if not failure_logged:
                logging.exception(
                    "Unexpected health-check error; retrying in %s seconds",
                    retry_cooldown,
                )
            failure_logged = True
