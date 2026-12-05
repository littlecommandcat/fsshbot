
import os
import json
import time
from pathlib import Path

import datetime
import aiohttp
import discord
from discord.ext import commands, tasks

STATUS_CHANNEL_ID = os.getenv("STATUS_CHANNEL")


class StatusSystem(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.status_channel: discord.TextChannel | None = None
        self._data_file = Path("status_data.json")
        self._session: aiohttp.ClientSession | None = None
        self._cache = {}

    async def cog_load(self):
        if not self._session or self._session.closed:
            self._session = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10))

        if not self.status_checker.is_running():
            self.status_checker.start()
            print("[Status] 狀態確認已啟動")

    async def cog_unload(self):
        self.status_checker.cancel()
        self._cache.clear()
        print("[Status] 狀態確認已停止")

        if isinstance(self._session, aiohttp.ClientSession) and not self._session.closed:
            await self._session.close()

    def load_data(self) -> dict:
        if not self._data_file.exists():
            return {}

        try:
            data = json.loads(self._data_file.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
        except (json.JSONDecodeError, ValueError, TypeError):
            return {}

    def save_data(self, data: dict):
        self._data_file.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    async def get_channel(self) -> discord.TextChannel | None:
        if self.status_channel:
            return self.status_channel

        if not STATUS_CHANNEL_ID:
            print("[Status] 未設定 STATUS_CHANNEL 環境變數")
            return None

        try:
            channel_id = int(STATUS_CHANNEL_ID)
            channel = self.bot.get_channel(channel_id) or await self.bot.fetch_channel(channel_id)

            if isinstance(channel, discord.TextChannel):
                self.status_channel = channel
                print(f"[Status] 已連接頻道: {channel.name}")
                return channel

        except (discord.HTTPException, ValueError) as error:
            print(f"[Status] 取得頻道失敗: {type(error).__name__}: {error}")

        return None

    async def check_health(self, url: str, *, method: str = "GET", allowed_status: list = []) -> bool:
        method = method.upper()

        if method not in {"GET", "POST", "PATCH", "DELETE"}:
            return False

        if not self._session or self._session.closed:
            return False

        try:
            async with self._session.request(
                method,
                url,
                allow_redirects=True,
            ) as resp:
                return resp.status in (
                    allowed_status or [
                        200, 201, 202, 204,
                        301, 302, 303, 307, 308,
                        401, 403, 405,
                    ]
                )

        except Exception as error:
            print(f"[Status] 請求檢查失敗: {error}")
            return False

    @tasks.loop(minutes=15)
    async def status_checker(self):
        await self.bot.wait_until_ready()

        channel = await self.get_channel()
        if not channel:
            return

        services = self.load_data()

        for sname, service in services.items():
            service_status = service.get("status", {})
            service_url = service.get("url", None)

            if not service_url:
                continue

            service_author = service.get("author", "未知設定者")

            on_data = service_status.get("on", {})
            service_on_message = on_data.get("message", "系統已上線")

            off_data = service_status.get("off", {})
            service_off_message = off_data.get("message", "系統已離線")

            method = service.get("method", "GET")
            allowed_status = service.get("allowed_status", [])

            raw_status = await self.check_health(service_url, method=method, allowed_status=allowed_status)

            current = self._cache.get(sname, {})

            # if current is None:
            #     self._cache[sname] = {
            #         "status": raw_status,
            #         "time": time.time(),
            #     }
            #     continue
            print(f"[Status] {sname} -> {raw_status}")
            if raw_status == current.get("status", True):
                continue

            elapse = f"{round(time.time() - current.get("time", -1), 1)}秒" if current.get("time", -1) != -1 else "無法獲取恢復時間"
            embed = discord.Embed(
                title=f"系統{'上線' if raw_status else '離線'}",
                timestamp=datetime.datetime.now(datetime.timezone.utc)
            )

            embed.set_author(name=service_author)

            view = None

            if raw_status:
                embed.description = service_on_message
                embed.color = discord.Color.green()
                if url := service.get("public_url"):
                    view = discord.ui.View()
                    view.add_item(
                        discord.ui.Button(
                            label="🔗前往",
                            url=url
                        )
                    )
            else:
                embed.description = service_off_message
                embed.color = discord.Color.red()

            self._cache[sname] = {
                "status": raw_status,
                "time": time.time(),
            }

            embed.add_field(
                name="Service",
                value=sname
            )

            if raw_status:
                embed.add_field(
                    name="Elapse",
                    value=elapse
                )

            embed.add_field(
                name="Method",
                value=f"```{method}```"
            )

            await channel.send(embed=embed, view=view)


async def setup(bot: commands.Bot):
    await bot.add_cog(StatusSystem(bot))
