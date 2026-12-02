import os
import asyncio
from contextlib import suppress

import discord
from discord.ext import commands, tasks

AFK_CHANNEL_ID = os.getenv("AFK_CHANNEL")


class AFKSystem(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.afk_channel: discord.VoiceChannel | None = None

    async def cog_load(self):
        if not AFK_CHANNEL_ID:
            print("[AFK] 未設定 AFK_CHANNEL 環境變數")
            return

        try:
            if int(AFK_CHANNEL_ID) <= 0:
                raise ValueError
        except ValueError:
            print("[AFK] AFK_CHANNEL 必須為有效的頻道 ID")
            return

        if not self.afk_checker.is_running():
            self.afk_checker.start()
            print("[AFK] 掛語音系統已啟動")

    async def cog_unload(self):
        self.afk_checker.cancel()
        
        self.afk_channel = None
        print("[AFK] 掛語音系統已停止檢查")

    async def get_channel(self) -> discord.VoiceChannel | None:
        if not AFK_CHANNEL_ID:
            return None

        try:
            channel_id = int(AFK_CHANNEL_ID)
            channel = self.bot.get_channel(channel_id) or await self.bot.fetch_channel(channel_id)
            if isinstance(channel, discord.VoiceChannel):
                self.afk_channel = channel
                return channel
            print("[AFK] AFK_CHANNEL 必須為語音頻道")
        except (discord.HTTPException, ValueError) as error:
            print(f"[AFK] 取得頻道失敗: {type(error).__name__}: {error}")

        self.afk_channel = None
        return None

    @tasks.loop(seconds=30)
    async def afk_checker(self):
        await self.bot.wait_until_ready()
        channel = await self.get_channel()
        if channel is None:
            return

        member = channel.guild.me
        if member is None:
            return

        permissions = channel.permissions_for(member)
        if not permissions.view_channel or not permissions.connect:
            print("[AFK] 缺少語音頻道的權限")
            return

        try:
            voice_client = channel.guild.voice_client
            if voice_client and voice_client.is_connected():
                if voice_client.channel.id != channel.id:
                    await voice_client.move_to(channel, timeout=30)
                    print(f"[AFK] 已移回語音頻道: {channel.name}")
                return

            if voice_client:
                await voice_client.disconnect(force=True)

            await channel.connect(reconnect=True, self_mute=True, self_deaf=True)
            print(f"[AFK] 已加入語音頻道: {channel.name}")
        except Exception as error:
            print(f"[AFK] 語音連線失敗: {error}")


async def setup(bot: commands.Bot):
    await bot.add_cog(AFKSystem(bot))
